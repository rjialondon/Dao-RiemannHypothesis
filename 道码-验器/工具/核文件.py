#!/usr/bin/env python3
"""将文件逐行交给道码。仅负责字节传输；所有 JSON、环境和核验规则在道码中。"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MAX_LINE = 65536


def send_lines(source, pipe):
    while True:
        line = source.readline(MAX_LINE + 3)
        if not line:
            pipe.write(b'END\n')
            return
        if line.endswith(b'\n'):
            line = line[:-1]
            if line.endswith(b'\r'):
                line = line[:-1]
        if len(line) > MAX_LINE:
            pipe.write(b'LIMIT\n')
            return
        if b'\0' in line:
            pipe.write(b'NUL\n')
            return
        pipe.write(str(len(line)).encode('ascii') + b'\n' + line + b'\n')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    parser.add_argument('--compiled', type=Path, help='本地同源编译的验器，默认用冻结香炉')
    args = parser.parse_args()
    if args.compiled:
        cmd = [str(args.compiled.resolve(strict=True))]
    else:
        engine = subprocess.check_output(['sh', ROOT / '香炉成品/取用.sh'], text=True).strip()
        cmd = [engine, ROOT / '源码/核验导出.dao']
    with args.file.open('rb') as source, subprocess.Popen(
        [*cmd, '--行流', '1'], stdin=subprocess.PIPE
    ) as child:
        try:
            with child.stdin as pipe:
                send_lines(source, pipe)
        except BrokenPipeError:
            pass  # 验器已有裁定，可以在文件中途关闭输入。
        return child.wait()


if __name__ == '__main__':
    try:
        sys.exit(main())
    except OSError as error:
        print(f"不能读取文件或启动验器：{error}", file=sys.stderr)
        sys.exit(6)
