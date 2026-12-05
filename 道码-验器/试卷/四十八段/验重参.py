"""逐行传输须保留重复选项，道码在读入第一行前裁定。"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled', type=Path)
    args = parser.parse_args()
    launch = [sys.executable, ROOT / '工具/核文件.py']
    if args.compiled:
        launch.extend(['--compiled', args.compiled.resolve(strict=True)])
    source = ROOT.parent / '验器-原/baseline/fixtures/identity-good.jsonl'
    options = [
        ('项深', 'term_depth', '96', '128'),
        ('输入节点', 'input_nodes', '16384', '32768'),
        ('生成节点', 'generated_nodes', '4096', '16384'),
        ('声明步数', 'declaration_steps', '65536', '2097152'),
        ('行限', 'line_limit', '16384', '131072'),
        ('公理许可', 'permitted_axioms', 'propext', 'Classical.choice'),
    ]
    rows = []
    for name, field, first, second in options:
        flag = '--' + name
        for values in ([first], [first, second], [second, first], [first, first]):
            command = [*launch, source]
            for value in values:
                command.extend([flag, value])
            proc = subprocess.run(command, capture_output=True, timeout=90, check=True)
            report = json.loads(proc.stdout)
            expected = ('accepted', 0, 12, 1) if len(values) == 1 else ('input-error', 4, 0, 0)
            actual = tuple(report[k] for k in ('status', 'code', 'line', 'checked'))
            if actual != expected or proc.stderr:
                raise ValueError((name, values, report, proc.stderr))
            if len(values) == 1:
                chosen = [first] if name == '公理许可' else int(first)
                if report.get(field) != chosen:
                    raise ValueError((name, values, report))
            elif field in report:
                raise ValueError((name, values, report))
            rows.append(dict(option=name, values=values, result=report))
    print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
