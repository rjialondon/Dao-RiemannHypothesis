#!/usr/bin/env python3
"""编排六卷道码小尺，比较独立预期；不实现 JSON 输入解析或证明核验业务。"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / '试卷' / '首段'
JOBS = (
    ('正反例', 'JSON/正反例.dao', 'JSON/正反期望.json', 73),
    ('字节例', 'JSON/字节例.dao', 'JSON/字节期望.json', 45),
    ('满额', 'JSON/满额.dao', 'JSON/满额期望.json', 1),
    ('小核', '小核/小核.dao', '../二十段/小核预期.json', 47),
    ('六形', '../二段/小核/六形.dao', '../二段/小核/预期.json', 26),
    ('常量', '../三段/小核/常量.dao', '../三段/小核/预期.json', 34),
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def output_hashes(code, stdout: bytes, stderr: bytes) -> dict:
    """完整 hash 是带长度的退出码、原始 stdout、原始 stderr 三段；无路径或时刻。"""
    parts = [json.dumps(code).encode('ascii'), stdout, stderr]
    complete = b''.join(len(part).to_bytes(8, 'big') + part for part in parts)
    return {'stdout_sha256': sha(stdout), 'stderr_sha256': sha(stderr),
            'complete_output_sha256': sha(complete)}


def json_records(raw: bytes) -> list:
    # 只读取测试的展示输出。宿主序列化对 U+0001 等保留原字，因此 strict=False。
    # 被测输入的严格解析完全由 严格JSON.dao 执行，本函数不接触其输入题目。
    text = raw.decode('utf-8')
    decoder = json.JSONDecoder(strict=False)
    records = []
    position = 0
    while position < len(text):
        while position < len(text) and text[position] in ' \t\r\n':
            position += 1
        if position == len(text):
            break
        value, position = decoder.raw_decode(text, position)
        records.append(value)
    return records


def compare(name: str, expected, stdout: bytes) -> dict:
    details = []
    if name in ('正反例', '小核', '六形', '常量'):
        actual = json_records(stdout)
        for index, item in enumerate(expected):
            got = actual[index] if index < len(actual) else None
            arity = item.get('arity', 3)
            match = (isinstance(got, list) and len(got) == arity
                     and type(got[0]) is int and got[0] == item['code']
                     and isinstance(got[2], str))
            if match and name == '正反例':
                match = got[1] == item['node']
                if match and got[0] == 0:
                    match = got[2] == ''
            if match and name in ('小核', '六形', '常量') and item['inferred'] is not None:
                match = got[1] == item['inferred']
            if match and 'remaining_steps' in item:
                match = type(got[3]) is int and got[3] == item['remaining_steps']
            if match and 'remaining_steps_max' in item:
                match = type(got[3]) is int and 0 <= got[3] <= item['remaining_steps_max']
            details.append({'name': item['name'], 'expected_code': item['code'],
                            'actual': got, 'matched': bool(match)})
        count = len(actual)
        expected_count = len(expected)
    elif name == '字节例':
        lines = stdout.decode('utf-8').splitlines()
        for index, code in enumerate(expected):
            got = lines[index] if index < len(lines) else None
            details.append({'name': f'byte-{index + 1:02}', 'expected_code': code,
                            'actual': got, 'matched': got == str(code)})
        count = len(lines)
        expected_count = len(expected)
    else:
        lines = stdout.decode('utf-8').splitlines()
        wanted = [str(expected['code']), str(expected['decoded_bytes'])]
        details.append({'name': 'full-65536-bytes', 'expected': wanted,
                        'actual': lines, 'matched': lines == wanted})
        count = 1 if lines == wanted else 0
        expected_count = 1
    matched = sum(item['matched'] for item in details)
    return {'actual_count': count, 'expected_count': expected_count,
            'matching': matched, 'results': details,
            'passed': count == expected_count and matched == expected_count}


def frozen_engine() -> tuple[Path, dict]:
    directory = ROOT / '香炉成品'
    manifest = load(directory / '来源.json')
    extracted = directory / manifest['extraction_root']
    for item in manifest['files']:
        path = extracted / item['path']
        if not path.is_file() or sha(path.read_bytes()) != item['sha256']:
            raise ValueError(f'固定香炉成套校验不符：{path}；请先运行 香炉成品/取用.sh')
    return extracted / '香炉', {
        'kind': 'frozen-xianglu', 'source_commit': manifest['built_from_daoma_commit'],
        'manifest_sha256': sha((directory / '来源.json').read_bytes())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--compiled-dir', type=Path,
                        help='使用目录中已编好的 正反例、字节例、满额、小核、六形、常量 六个程序；本脚本不编译')
    parser.add_argument('--evidence-dir', type=Path, help='回单和完整输出目录；默认新建系统临时目录')
    parser.add_argument('--timeout', type=float, default=120,
                        help='每卷秒数上限，默认 120；超时记失败，继续其他卷')
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error('--timeout 必须大于 0')
    evidence = (args.evidence_dir.resolve() if args.evidence_dir else
                Path(tempfile.mkdtemp(prefix='dao-riemann-small-')))
    evidence.mkdir(parents=True, exist_ok=True)
    try:
        if args.compiled_dir:
            engine = None
            backend = {'kind': 'precompiled', 'directory': str(args.compiled_dir.resolve())}
        else:
            engine, backend = frozen_engine()
    except (OSError, ValueError, KeyError) as error:
        print(json.dumps({'passed': False, 'setup_error': str(error),
                          'evidence_dir': str(evidence)}, ensure_ascii=False))
        return 2

    modules = [ROOT / '源码/输入/严格JSON.dao', ROOT / '源码/核验/小核.dao']
    before = {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in modules}
    receipts = []
    for name, source_name, expected_name, fixed_count in JOBS:
        source = TESTS / source_name
        expected_file = TESTS / expected_name
        executable = (args.compiled_dir.resolve() / name) if engine is None else engine
        command = [str(executable)] if engine is None else [str(engine), str(source)]
        start = time.monotonic()
        code, stdout, stderr, error = None, b'', b'', None
        try:
            run = subprocess.run(command, cwd=source.parent, capture_output=True,
                                 timeout=args.timeout, check=False)
            code, stdout, stderr = run.returncode, run.stdout, run.stderr
        except subprocess.TimeoutExpired as exc:
            stdout, stderr = exc.stdout or b'', exc.stderr or b''
            error = 'timeout'
        except OSError as exc:
            error = str(exc)
        (evidence / f'{name}.stdout').write_bytes(stdout)
        (evidence / f'{name}.stderr').write_bytes(stderr)
        try:
            result = compare(name, load(expected_file), stdout)
        except (ValueError, TypeError, KeyError, UnicodeError) as exc:
            result = {'passed': False, 'actual_count': None, 'expected_count': fixed_count,
                      'matching': 0, 'comparison_error': str(exc), 'results': []}
        receipt = {
            'name': name, 'exit_code': code, 'stderr_empty': not stderr,
            'seconds': round(time.monotonic() - start, 3), 'launch_error': error,
            'source': source_name, 'source_sha256': sha(source.read_bytes()),
            'expected': expected_name, 'expected_sha256': sha(expected_file.read_bytes()),
            'executable_sha256': sha(executable.read_bytes()) if executable.is_file() else None,
            **output_hashes(code, stdout, stderr), **result,
        }
        receipt['passed'] = (result['passed'] and result['expected_count'] == fixed_count
                             and code == 0 and not stderr and error is None)
        receipts.append(receipt)
        print(json.dumps({key: receipt[key] for key in (
            'name', 'passed', 'exit_code', 'actual_count', 'expected_count', 'matching',
            'stdout_sha256', 'stderr_sha256', 'complete_output_sha256')}, ensure_ascii=False))

    after = {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in modules}
    stable = before == after
    output_manifest = [{key: item[key] for key in (
        'name', 'exit_code', 'stdout_sha256', 'stderr_sha256', 'complete_output_sha256')}
        for item in receipts]
    receipt = {'schema_version': 1, 'scope': 'JSON 119 案 + 首段小核 47 案 + 六形小核 26 案 + 常量小核 34 案；非全 Lean、非黎曼证明',
               'backend': backend, 'module_sha256': before, 'modules_unchanged': stable,
               'passed': stable and all(item['passed'] for item in receipts),
               'expected_total': sum(job[3] for job in JOBS), 'matching': sum(item['matching'] for item in receipts),
               'complete_output_manifest_sha256': sha(json.dumps(output_manifest, sort_keys=True,
                                                                 ensure_ascii=False).encode('utf-8')),
               'jobs': receipts}
    (evidence / '回单.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n',
                                       encoding='utf-8')
    print(json.dumps({key: receipt[key] for key in (
        'passed', 'expected_total', 'matching', 'modules_unchanged',
        'complete_output_manifest_sha256')} | {'evidence_dir': str(evidence)}, ensure_ascii=False))
    return 0 if receipt['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
