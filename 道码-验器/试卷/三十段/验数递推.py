#!/usr/bin/env python3
"""从固定正文闭包复原每道题，按行送道码；只比对公开的预期。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled', type=Path)
    parser.add_argument('--题册', type=Path, default=HERE / '递推题.json')
    args = parser.parse_args()
    launch = [sys.executable, HERE.parents[1] / '工具/核文件.py', '--声明步数', '524288']
    if args.compiled:
        launch.extend(['--compiled', args.compiled.resolve(strict=True)])

    spec = json.loads(args.题册.read_text())
    base_path = args.题册.parent / spec['base']
    base = base_path.read_bytes()
    if hashlib.sha256(base).hexdigest() != spec['base_sha256']:
        raise ValueError('原题签不合')
    records = base.rstrip(b'\n').split(b'\n')
    count = spec.get('prefix_lines', len(records) - 1)
    if not 0 < count < len(records):
        raise ValueError('题首截取行数越界')
    prefix = b'\n'.join(records[:count])
    checks = [(base, base_path.stem, 'accepted', spec.get('base_checked', 148), None)]
    for case in spec['cases']:
        suffix = [json.dumps(row, ensure_ascii=case.get('ensure_ascii', False), sort_keys=True, separators=(',', ':')).encode()
                  for row in case['suffix']]
        data = b'\n'.join([prefix, *suffix]) + b'\n'
        if hashlib.sha256(data).hexdigest() != case['sha256']:
            raise ValueError(case['name'] + ' 输入签不合')
        checks.append((data, case['name'], case['expected'], case['checked'], case.get('reason')))

    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / '数题.jsonl'
        for data, name, expected, checked, reason in checks:
            path.write_bytes(data)
            proc = subprocess.run([*launch, path], capture_output=True, check=True, timeout=180)
            report = json.loads(proc.stdout)
            passed = (not proc.stderr and report['status'] == expected and
                      report['checked'] == checked and report['line'] == data.count(b'\n') and
                      report['declaration_steps'] == 524288 and
                      (reason is None or report['reason'] == reason))
            print(json.dumps(dict(name=name, passed=passed, report=report), ensure_ascii=False), flush=True)
            if not passed:
                return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
