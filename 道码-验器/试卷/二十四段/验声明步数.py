"""在文件入口切换声明预算，核对同一份输入的实际停点与回单。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]
CLOSURE = ROOT / '试卷/二十三段/导出/closure-7151.jsonl'
FIXTURES = Path(__file__).resolve().parent / '导出'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled', type=Path)
    args = parser.parse_args()
    command = [sys.executable, ROOT / '工具/核文件.py']
    if args.compiled:
        binary = args.compiled.resolve(strict=True)
        command.extend(['--compiled', binary])
        native = [binary]
    else:
        binary = subprocess.check_output(['sh', ROOT / '香炉成品/取用.sh'], text=True).strip()
        native = [binary, ROOT / '源码/核验导出.dao']
    cases = [
        (CLOSURE, None, 'incomplete', 986, 55),
        (CLOSURE, 65536, 'incomplete', 986, 55),
        (CLOSURE, 131072, 'incomplete', 986, 55),
        (CLOSURE, 262144, 'accepted', 986, 56),
        (CLOSURE, 2097152, 'accepted', 986, 56),
        (FIXTURES / 'major-7151-wrong.jsonl', 262144, 'invalid', 986, 55),
        (FIXTURES / 'major-body-8192.jsonl', 262144, 'accepted', 8192, 307),
    ]
    records = []
    for source, budget, status, line, count in cases:
        opts = [] if budget is None else ['--声明步数', str(budget)]
        run = subprocess.run([*command, *opts, source], capture_output=True, check=True, timeout=180)
        report = json.loads(run.stdout)
        assert not run.stderr and (report['status'], report['line'], report['checked']) == (status, line, count)
        assert report['declaration_steps'] == budget if budget is not None else 'declaration_steps' not in report
        records.append(dict(fixture=str(source.relative_to(ROOT)), budget=budget, report=report,
                            input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                            stdout_sha256=hashlib.sha256(run.stdout).hexdigest()))
    # 复用真实 gcd 定理依赖闭包。错证只改末行 value 引用，正反例用相同的许可。
    gcd = ROOT / '试卷/三十六段/next.jsonl'
    raw = gcd.read_bytes()
    before, last = raw.rstrip(b'\n').rsplit(b'\n', 1)
    theorem = json.loads(last)
    assert theorem['thm']['value'] == 8272 and theorem['thm']['type'] == 8194
    theorem['thm']['value'] = theorem['thm']['type']
    wrong = before + b'\n' + json.dumps(theorem, sort_keys=True, separators=(',', ':')).encode() + b'\n'
    with tempfile.TemporaryDirectory() as tmp:
        changed = Path(tmp) / 'gcd-wrong.jsonl'
        changed.write_bytes(wrong)
        for source, budget, expected, count in [
            (gcd, 524288, 'incomplete', 277),
            (gcd, 1048576, 'accepted', 278),
            (changed, 1048576, 'invalid', 277),
        ]:
            options = ['--声明步数', str(budget), '--输入节点', '8192', '--公理许可', 'Quot.sound']
            run = subprocess.run([*command, *options, source], capture_output=True, check=True, timeout=180)
            report = json.loads(run.stdout)
            assert not run.stderr and (report['status'], report['line'], report['checked']) == (expected, 10110, count)
            assert report['declaration_steps'] == budget and report['used_axioms'] == ['Quot.sound']
            records.append(dict(fixture=source.name, budget=budget, report=report,
                                input_sha256=hashlib.sha256(source.read_bytes()).hexdigest()))
    for raw in ('0', '65537', '262145', '1048577', '2097153', '-1', 'many'):
        run = subprocess.run([*native, '--行流', '1', '--声明步数', raw],
                             input=b'END\n', capture_output=True, check=True, timeout=30)
        report = json.loads(run.stdout)
        assert not run.stderr and (report['status'], report['line'], report['checked']) == ('input-error', 0, 0)
        records.append(dict(rejected_option=raw, report=report))
    print(json.dumps(records, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
