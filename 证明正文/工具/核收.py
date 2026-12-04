#!/usr/bin/env python3
"""核对收存字节，不编译 Lean、不执行上游脚本、不判数学证明。"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def sha_file(path):
    sha = hashlib.sha256()
    size = 0
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            sha.update(chunk)
            size += len(chunk)
    return size, sha.hexdigest()


def local_path(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('清单路径越界：' + relative)
    return path


def check_file(root, record):
    path = local_path(root, record['path'])
    if not path.is_file():
        return dict(path=record['path'], ok=False, error='missing')
    size, sha = sha_file(path)
    return dict(path=record['path'], bytes=size, sha256=sha,
                ok=size == record['bytes'] and sha == record['sha256'])


def stream_export(root, record, zstd):
    path = local_path(root, record['path'])
    sha, size, lines = hashlib.sha256(), 0, 0
    head = bytearray()
    head_done = False
    with tempfile.TemporaryFile() as err:
        process = subprocess.Popen([zstd, '-d', '-c', '--', str(path)],
                                   stdout=subprocess.PIPE, stderr=err)
        try:
            for chunk in iter(lambda: process.stdout.read(4 * 1024 * 1024), b''):
                sha.update(chunk)
                size += len(chunk)
                lines += chunk.count(b'\n')
                if not head_done:
                    part, separator, _ = chunk.partition(b'\n')
                    head.extend(part[:max(0, 65536 - len(head))])
                    head_done = bool(separator) or len(head) >= 65536
            code = process.wait()
        finally:
            process.stdout.close()
            if process.poll() is None:
                process.kill()
                process.wait()
        err.seek(0)
        error = err.read(4096).decode('utf-8', errors='replace')
    expected = record['uncompressed']
    result = dict(path=record['path'], representation='uncompressed_ndjson',
                  bytes=size, sha256=sha.hexdigest(),
                  newline_count=lines, zstd_exit_code=code,
                  first_line=head.decode('utf-8', errors='replace'),
                  stderr=error,
                  ok=(code == 0 and size == expected['bytes']
                      and sha.hexdigest() == expected['sha256']))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--根', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--回单', type=Path, help='不指定时只输出，不改任何收存件')
    args = parser.parse_args()
    root = args.根.resolve()
    lock = json.loads((root / '来源锁.json').read_text())
    inventory = json.loads((root / '源码清单.json').read_text())
    zstd = shutil.which('zstd')
    if not zstd:
        raise SystemExit('缺 zstd：未核收，不给通过')
    rows = [check_file(root, row) for row in inventory['files']]
    rows.extend(check_file(root, row) for row in lock['local_support_files'])
    exports = []
    for record in lock['exports']:
        if record['status'] != 'local':
            continue
        compressed = check_file(root, record)
        rows.append(compressed)
        if compressed['ok']:
            print('流式核对 ' + record['path'], file=sys.stderr, flush=True)
            exports.append(stream_export(root, record, zstd))
        else:
            exports.append(dict(path=record['path'], ok=False,
                                error='压缩件不合，停止读取该件'))
    report = dict(schema=1, checked_utc=datetime.now(timezone.utc).isoformat(),
                  scope='file integrity only; no theorem verification',
                  source_build_performed=False, proof_checked=False,
                  daocode_full_proof_checked=False,
                  files_checked=len(rows), files_matched=sum(row['ok'] for row in rows),
                  failed_files=[row for row in rows if not row['ok']], exports=exports,
                  all_ok=all(row['ok'] for row in rows + exports))
    if args.回单:
        args.回单.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['all_ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
