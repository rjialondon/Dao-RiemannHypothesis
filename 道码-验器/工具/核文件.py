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
    parser.add_argument('--声明步数', type=int, choices=(65536, 131072, 262144, 524288, 1048576, 2097152),
                        help='每项声明的步数预算；省略时保留固定默认回单')
    parser.add_argument('--项深', type=int, choices=(64, 96), help='导入及内核的项深限额，默认为 64')
    parser.add_argument('--输入节点', type=int, choices=(4096, 8192, 16384), help='一项声明及证明允许的展开节点数')
    parser.add_argument('--生成节点', type=int, choices=(4096, 8192, 16384), help='一次移位、代入或核内构造允许的节点数')
    parser.add_argument('--行限', type=int, choices=(16384, 32768, 65536, 131072), help='逐行最多接收多少条记录')
    parser.add_argument('--公理许可', choices=('propext', 'Quot.sound', 'propext,Quot.sound', 'Classical.choice',
                                             'propext,Classical.choice', 'Quot.sound,Classical.choice',
                                             'propext,Quot.sound,Classical.choice'), help='显式许可此公理；缺省保持空许可')
    args = parser.parse_args()
    if args.compiled:
        cmd = [str(args.compiled.resolve(strict=True))]
    else:
        engine = subprocess.check_output(['sh', ROOT / '香炉成品/取用.sh'], text=True).strip()
        cmd = [engine, ROOT / '源码/核验导出.dao']
    stream_args = ['--行流', '1']
    if args.声明步数 is not None:
        stream_args.extend(['--声明步数', str(args.声明步数)])
    if args.项深 is not None:
        stream_args.extend(['--项深', str(args.项深)])
    if args.输入节点 is not None:
        stream_args.extend(['--输入节点', str(args.输入节点)])
    if args.生成节点 is not None:
        stream_args.extend(['--生成节点', str(args.生成节点)])
    if args.行限 is not None:
        stream_args.extend(['--行限', str(args.行限)])
    if args.公理许可 is not None:
        stream_args.extend(['--公理许可', args.公理许可])
    with args.file.open('rb') as source, subprocess.Popen(
        [*cmd, *stream_args], stdin=subprocess.PIPE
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
