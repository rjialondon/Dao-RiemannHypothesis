"""覆盖文件传输、即时核验、截断和真实的归纳族头。只编排输入与预期。"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled', type=Path)
    args = parser.parse_args()
    launch = [sys.executable, ROOT / '工具/核文件.py']
    if args.compiled:
        engine = [args.compiled.resolve(strict=True)]
        launch.extend(['--compiled', *engine])
    else:
        exe = subprocess.check_output(['sh', ROOT / '香炉成品/取用.sh'], text=True).strip()
        engine = [exe, ROOT / '源码/核验导出.dao']
    good = (ROOT.parent / '验器-原/baseline/fixtures/identity-good.jsonl').read_bytes()
    eq = (ROOT / '试卷/五段/导出/readable-first-Eq.jsonl').read_bytes()
    head, rest = good.split(b'\n', 1)
    end = good.count(b'\n')
    future = good + b'{"future":{}}\n'
    padded = b'\n'.join(row.ljust(24000) for row in good.splitlines()) + b'\n'
    tests = [
        ('good', good, 'accepted', end, 1),
        ('large-good', padded, 'accepted', end, 1),
        ('last-no-lf', good.rstrip(b'\n'), 'accepted', end, 1),
        ('crlf', good.replace(b'\n', b'\r\n'), 'accepted', end, 1),
        ('blank-after-good', good + b'\n', 'input-error', end+1, 1),
        ('literal-end-after-good', good + b'END\n', 'input-error', end+1, 1),
        ('pending-rule-after-good', future, 'unsupported', end+1, 1),
        ('ref-to-earlier', (ROOT/'试卷/六段/导出/inst-delta-nested.jsonl').read_bytes(), 'accepted', 23, 3),
        ('limit-exact', head.ljust(65536) + b'\n' + rest, 'accepted', end, 1),
        ('limit-over', head.ljust(65537) + b'\n', 'incomplete', 1, 0),
        ('nul', good + b'{}\x00\n', 'input-error', end+1, 1),
        ('bad-utf8', b'{"x":"\xff"}\n', 'input-error', 1, 0),
        ('empty', b'', 'input-error', 0, 0),
        ('Eq', eq, 'accepted', 60, 3),
    ]
    # 从同一继承清单取现役预期，保留早期原题的文件签。
    sys.path.insert(0, str(ROOT / '工具'))
    from 验首段 import load_cases, 现役清单
    cases, _ = load_cases(现役清单())
    names = {'eq-iota', 'eq-neutral', 'bool-iota-true-wrong', 'atomic-2', 'atomic-28',
             'atomic-29', 'bad-definition-before-group', 'readable-first-quot',
             'quot-prefix-121', 'quot-prefix-150', 'quot-flip-65', 'quot-dup',
             'quot-use-lift', 'quot-use-ind-bad', 'quot-use-overapply', 'quot-let-bad',
             'field-prefix-185', 'field-larger-sort', 'field-negative-occurrence', 'field-use-add-wrong',
             'fields-many-use-good', 'fields-many-use-wrong', 'fields-indexed', 'fields-hidden-elim',
             'hadd-original','hadd-swap','hadd-assoc','hadd-omit-v','hadd-omit-w',
             'hadd-first-projection','imax-zero-free','imax-positive','imax-conditional',
             'max-inst-reorder','free-erased-rhs','hadd-param-beta-bad'}
    names.update(c["name"] for c in cases if c["name"].startswith(("proj-", "readable-prefix-", "hadd-wrong-")))
    names.update({"hadd-258", "hadd-265", "baseline-upstream-proj-from-prop"})
    names.update(c["name"] for c in cases if c["name"].startswith(("tree-", "rec-")))
    names.update({"nat-first", "expression-count-limit", "expression-depth-limit", "imax-symbolic-open", "eq-poly-aliases"})
    names.update(c["name"] for c in cases if c["name"].startswith(("nat-", "index-", "distance-", "twins-", "cond-", "cost-", "k-", "keys-", "spine-", "major-", "convert-", "void-", "annot-", "nested-closure-", "nest28-", "nest29-")))
    names.update(c["name"] for c in cases if c["name"].startswith("arith31-") and c["name"] != "arith31-char-closure")
    names.update(c["name"] for c in cases if c["name"].startswith("str32-"))
    names.update(c["name"] for c in cases if c["name"].startswith(("axiom33-", "nodes34-", "func35-", "qs36-", "eta37-", "nodes38-", "congr39-", "names41-", "choice42-", "level44-", "spine45-", "depth46-", "opaque47-")))
    assert names <= {case['name'] for case in cases}
    for case in cases:
        if case['name'] in names:
            raw = (ROOT/case['fixture']).read_bytes()
            assert hashlib.sha256(raw).hexdigest() == case['sha256']
            tests.append((case['name'], raw, case.get('stream_status', case['expected']), case.get('stream_line', case['line']), case.get('stream_checked', case['checked'])))
    # 多一条有效记录时，逐行入口应在解码新记录前报限，并保留前面已核的计数。
    full = (ROOT/'试卷/二十二段/导出/keys-lines-8192.jsonl').read_bytes()
    tests.append(('keys-lines-8193', full + b'{"ie":8175,"natVal":"8175"}\n', 'accepted', 8193, 5))
    prefix, last = full.rstrip(b'\n').rsplit(b'\n', 1)
    decl = json.loads(last)
    assert decl['def']['type'] == 1 and decl['def']['value'] == 8174
    decl['def']['type'] = 0
    wrong = prefix + b'\n' + json.dumps(decl, sort_keys=True, separators=(',', ':')).encode() + b'\n'
    tests.append(('keys-lines-wrong-type', wrong, 'invalid', 8192, 4))
    # 用连续编号扩至现役整卷上限。最后一条也必须实际读取并检查引用。
    extra = b''.join(json.dumps({'ie': n, 'natVal': str(n)}, separators=(',', ':')).encode() + b'\n'
                     for n in range(8175, 8175 + 8191))
    before_last = full + extra
    last = b'{"ie":16366,"natVal":"16366"}\n'
    tests.append(('convert-lines-16384', before_last + last, 'accepted', 16384, 5))
    tests.append(('convert-lines-bad-last', before_last + b'{"ie":16366,"app":{"fn":16367,"arg":0}}\n',
                  'input-error', 16384, 5))
    tests.append(('convert-lines-16385', before_last + last + b'{"ie":16367,"natVal":"0"}\n',
                  'incomplete', 16385, 5))
    depth_cases = {case['name']: case for case in cases if 'term_depth' in case}
    reasons = {case['name']: case['reason'] for case in cases if case['name'].startswith(('nest28-', 'nest29-', 'arith31-', 'level44-', 'spine45-', 'opaque47-'))}
    reasons['nested-closure-10297-524288'] = '支持范围内声明均通过'
    policy_cases = {c['name']: c for c in cases if 'axiom_policy' in c}
    node_cases = {c['name']: c for c in cases if c['name'].startswith(('nodes34-', 'nodes38-'))}
    rows = []
    def check(name, data, result, expected):
        report = json.loads(result.stdout)
        actual = [report[k] for k in ('status', 'line', 'checked')]
        passed = actual == list(expected) and result.returncode == 0 and not result.stderr
        if name in policy_cases:
            case = policy_cases[name]
            passed = (passed and report.get('permitted_axioms') == case['axiom_policy'].split(',')
                      and report.get('used_axioms') == case['used_axioms'] and report['reason'] == case['reason'])
        if name in node_cases:
            case = node_cases[name]
            passed &= report.get('input_nodes') == case.get('input_nodes') and report.get('reason') == case['reason']
        if name in depth_cases:
            case = depth_cases[name]
            passed &= report.get('term_depth') == case['term_depth'] and report['reason'] == case['reason']
        if name in reasons:
            passed = passed and report.get('reason') == reasons[name]
        rows.append(dict(case=name, input_sha256=hashlib.sha256(data).hexdigest(),
                         stdout_sha256=hashlib.sha256(result.stdout).hexdigest(),
                         actual=actual, expected=expected, passed=passed))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / '原文'
        for name, data, status, line, checked in tests:
            path.write_bytes(data)
            flags = ['--公理许可', policy_cases[name]['axiom_policy']] if name in policy_cases else []
            if name in depth_cases:
                flags.extend(['--项深', str(depth_cases[name]['term_depth'])])
            if name in node_cases and 'input_nodes' in node_cases[name]:
                flags.extend(['--输入节点', str(node_cases[name]['input_nodes'])])
            proc = subprocess.run([*launch, *flags, path], capture_output=True, timeout=45)
            check(name, data, proc, (status, line, checked))
        # 显式扩容只改行数，刚好到限仍须读完最后一条，越限保留前序已核数。
        extended = before_last + last + b''.join(
            json.dumps({'ie': n, 'natVal': str(n)}, separators=(',', ':')).encode() + b'\n'
            for n in range(16367, 32751))
        for name, data, status, line in [
            ('explicit-32768', extended, 'accepted', 32768),
            ('explicit-32769', extended + b'{"ie":32751,"natVal":"0"}\n', 'incomplete', 32769),
        ]:
            path.write_bytes(data)
            proc = subprocess.run([*launch, '--行限', '32768', path], capture_output=True, timeout=180)
            check(name, data, proc, (status, line, 5))
            report = json.loads(proc.stdout)
            rows[-1]['passed'] &= report.get('line_limit') == 32768 and 'permitted_axioms' not in report
        extended += b''.join(
            json.dumps({'ie': n, 'natVal': str(n)}, separators=(',', ':')).encode() + b'\n'
            for n in range(32751, 131055))
        for name, data, status, line in [
            ('explicit-131072', extended, 'accepted', 131072),
            ('explicit-131073', extended + b'{}\n', 'incomplete', 131073),
        ]:
            path.write_bytes(data)
            proc = subprocess.run([*launch, '--行限', '131072', path], capture_output=True, timeout=360)
            check(name, data, proc, (status, line, 5))
            report = json.loads(proc.stdout)
            rows[-1]['passed'] &= report.get('line_limit') == 131072
            if status == 'incomplete':
                rows[-1]['passed'] &= report['reason'] == '逐行输入超过131072条记录'
    # 真实闭包用明示的同一档预算核对正本、错本及下一处未覆盖的规则。
    profiles = [
        ('convert-closure-8736', 262144, 'accepted', 6499, 200),
        ('convert-8736-wrong', 262144, 'invalid', 6499, 199),
        ('convert-closure-8805', 262144, 'incomplete', 6683, 205),
        ('convert-closure-8805', 524288, 'accepted', 6683, 206),
        ('void-8805-wrong', 524288, 'invalid', 6683, 205),
        ('void-closure-9938', 524288, 'accepted', 9806, 360),
        ('annot-9938-bad-default', 524288, 'invalid', 9813, 355),
        ('annot-9938-wrong-type', 524288, 'unsupported', 9812, 355),
        ('nested-closure-10297', 524288, 'accepted', 10165, 378),
    ]
    profiles.append(('arith31-char-closure', 524288, 'accepted', 5151, 190))
    reasons['arith31-char-closure-524288'] = '支持范围内声明均通过'
    profiles.append(('arith31-limit-cost', 524288, 'invalid', 107, 7))
    by_name = {case['name']: case for case in cases}
    for name, budget, status, line, checked in profiles:
        path = ROOT / by_name[name]['fixture']
        proc = subprocess.run([*launch, '--声明步数', str(budget), path], capture_output=True, timeout=180)
        check(f'{name}-{budget}', path.read_bytes(), proc, (status, line, checked))
        rows[-1]['declaration_steps'] = json.loads(proc.stdout).get('declaration_steps')
        rows[-1]['passed'] = rows[-1]['passed'] and rows[-1]['declaration_steps'] == budget
    for label, fixture, status, line, count in [
        ('succ-mul', '三十三段/正文/nat-succ-mul.jsonl', 'accepted', 1809, 73),
        ('succ-mul-wrong-addend', '三十四段/succ-mul-wrong-addend.jsonl', 'invalid', 1812, 72),
    ]:
        path = ROOT / '试卷' / fixture
        proc = subprocess.run([*launch, '--输入节点', '8192', '--声明步数', '524288', path],
                              capture_output=True, timeout=180)
        check(label, path.read_bytes(), proc, (status, line, count))
        report = json.loads(proc.stdout)
        rows[-1]['passed'] &= report.get('input_nodes') == 8192 and report.get('declaration_steps') == 524288
    # 真实定理有共享子项。单项预算与核验步数分别传入，相同预算还须拒绝错证。
    modular = ROOT / '试卷/三十八段/nat-modCore-eq.jsonl'
    original = modular.read_bytes()
    prefix, last = original.rstrip(b'\n').rsplit(b'\n', 1)
    record = json.loads(last)
    assert record['thm']['type'] == 6323 and record['thm']['value'] == 6711
    record['thm']['value'] = record['thm']['type']
    wrong = prefix + b'\n' + json.dumps(record, separators=(',', ':'), sort_keys=True).encode() + b'\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / '定理'
        for name, raw, nodes, expected in [
            ('modCore-original-8192', original, 8192, ('incomplete', 8168, 229)),
            ('modCore-original-16384', original, 16384, ('accepted', 8251, 230)),
            ('modCore-wrong-16384', wrong, 16384, ('invalid', 8251, 229)),
        ]:
            path.write_bytes(raw)
            cmd = [*launch, '--输入节点', str(nodes), '--声明步数', '1048576', '--公理许可', 'propext', path]
            proc = subprocess.run(cmd, capture_output=True, timeout=180)
            check(name, raw, proc, expected)
            report = json.loads(proc.stdout)
            rows[-1]['passed'] &= (report.get('input_nodes') == nodes
                                   and report.get('declaration_steps') == 1048576
                                   and report.get('used_axioms') == ['propext'])
    # 两次调用的实参可归约到同一值。错题保留原证明，把等式右侧改成其后继。
    source = (ROOT / '试卷/三十八段/next.jsonl').read_bytes()
    prefix, theorem = source.rstrip(b'\n').rsplit(b'\n', 1)
    assert json.loads(theorem)['thm']['type'] == 7027
    suffix = (ROOT / '试卷/三十九段/mod-eq-succ.tail.jsonl').read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / '同首题'
        for name, raw, expected in [
            ('modCore-eq-mod', source, ('accepted', 8882, 249)),
            ('modCore-eq-succ', prefix + b'\n' + suffix, ('invalid', 8886, 248)),
        ]:
            path.write_bytes(raw)
            cmd = [*launch, '--输入节点', '16384', '--声明步数', '1048576', '--公理许可', 'propext', path]
            proc = subprocess.run(cmd, capture_output=True, timeout=180)
            check(name, raw, proc, expected)
            report = json.loads(proc.stdout)
            rows[-1]['passed'] &= (report.get('input_nodes') == 16384
                                   and report.get('declaration_steps') == 1048576
                                   and report.get('used_axioms') == ['propext'])
    # 保留 gcd_rec 原证明。两道变式改等式右侧，另有一题用命题自身充当证明。
    gcd_source = (ROOT / '试卷/三十九段/next.jsonl').read_bytes()
    leading, last = gcd_source.rstrip(b'\n').rsplit(b'\n', 1)
    assert json.loads(last)['thm']['type'] == 10939
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'gcd.jsonl'
        for case, tail, expected in [
            ('gcd-rec', None, ('accepted', 13362, 334)),
            ('gcd-rec-add-zero', '加零', ('accepted', 13368, 334)),
            ('gcd-rec-wrong-proof', '错证', ('invalid', 13362, 333)),
            ('gcd-rec-rem-reversed', '反余', ('incomplete', 13366, 333)),
        ]:
            raw = gcd_source
            if tail:
                raw = leading + b'\n' + (ROOT / f'试卷/四十段/{tail}.tail.jsonl').read_bytes()
            path.write_bytes(raw)
            proc = subprocess.run([*launch, '--输入节点', '16384', '--声明步数', '1048576',
                                   '--公理许可', 'propext,Quot.sound', path], capture_output=True, timeout=180)
            check(case, raw, proc, expected)
            rows[-1]['passed'] &= json.loads(proc.stdout).get('used_axioms') == ['propext', 'Quot.sound']
    # 连续编号与两外家原器共用。填充名字之后，原证明会同时引用高位声明名与绑定名。
    padding = b''.join(json.dumps({'in': i, 'str': {'pre': 0, 'str': f'z{i}'}}, separators=(',', ':')).encode() + b'\n'
                       for i in range(1, 4097))
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / '名表'
        for case, status, checked in [('high', 'accepted', 2), ('wrong', 'invalid', 1)]:
            meta, body = (ROOT / f'试卷/四十一段/{case}.jsonl').read_bytes().split(b'\n', 1)
            raw = meta + b'\n' + padding + body
            path.write_bytes(raw)
            proc = subprocess.run([*launch, path], capture_output=True, timeout=90)
            check('names41-dense-' + case, raw, proc, (status, 4111, checked))
    # 同一输入，单独变更生成项的上限。错证保留原定理类型和所有前序声明。
    original = (ROOT / '试卷/四十二段/inv-pos.jsonl').read_bytes()
    prefix, last = original.rstrip(b'\n').rsplit(b'\n', 1)
    theorem = json.loads(last)
    theorem['thm']['value'] = theorem['thm']['type']
    wrong = prefix + b'\n' + json.dumps(theorem, sort_keys=True, separators=(',', ':')).encode() + b'\n'
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / '代入题'
        for label, data, limit, status, count in [
            ('explicit-low', original, 4096, 'incomplete', 717),
            ('explicit-high', original, 8192, 'accepted', 718),
            ('wrong-proof', wrong, 8192, 'invalid', 717),
        ]:
            path.write_bytes(data)
            cmd = [*launch, '--输入节点', '16384', '--声明步数', '1048576', '--行限', '65536',
                   '--公理许可', 'propext,Quot.sound,Classical.choice', '--生成节点', str(limit), path]
            proc = subprocess.run(cmd, capture_output=True, timeout=180)
            check('generated43-' + label, data, proc, (status, 21508, count))
            report = json.loads(proc.stdout)
            rows[-1]['passed'] &= (report.get('generated_nodes') == limit
                                   and report.get('input_nodes') == 16384
                                   and report.get('used_axioms') == ['propext', 'Quot.sound', 'Classical.choice'])
            if status == 'incomplete':
                rows[-1]['passed'] &= report['reason'] == '生成项超过4096节点'
    frames = b''.join(str(len(row)).encode()+b'\n'+row+b'\n' for row in good.splitlines())
    for name, data, status, line, checked in [
        ('source-interrupted', frames, 'execution-error', end+1, 1),
        ('short-frame', b'99\n{}\n', 'execution-error', 1, 0),
    ]:
        proc = subprocess.run([*engine, '--行流', '1'], input=data, capture_output=True, timeout=45)
        check(name, data, proc, (status, line, checked))
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    return 0 if all(x['passed'] for x in rows) else 1


if __name__ == '__main__':
    sys.exit(main())
