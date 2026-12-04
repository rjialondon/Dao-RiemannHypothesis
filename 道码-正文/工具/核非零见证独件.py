#!/usr/bin/env python3
"""仅复验固定非零辅助的道码独件；原器另核，不把这里的对照当数学核。"""
import argparse
import hashlib
import json
import shutil
import subprocess
import time
from pathlib import Path

if not __debug__:
    raise SystemExit('本复验依赖断言，禁止 Python -O / PYTHONOPTIMIZE。')

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--binary', type=Path, required=True)
parser.add_argument('--source-lock', type=Path, required=True)
parser.add_argument('--reference', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
root = Path.cwd()
out = args.output.resolve()
out.mkdir(parents=True, exist_ok=False)
reference = args.reference.resolve()
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
def unique_fields(pairs):
    value = {}
    for key, item in pairs:
        assert key not in value, ('duplicate JSON field', key)
        value[key] = item
    return value
lock = json.loads(args.source_lock.read_text())
sources = {p: sha(root / p) for p in lock['sources']}
assert sources == lock['sources']
standalone = out / '空目录'
standalone.mkdir()
binary = standalone / '非零见证'
shutil.copyfile(args.binary, binary)
binary.chmod(0o700)
binary_sha = sha(binary)
assert binary_sha == sha(args.binary)
cases = [('positive', [], 'actual-daocode.ndjson'), ('negative', ['bad'], 'bad-proof.ndjson'),
         ('invalid', ['wrong'], 'invalid.stdout.txt'), ('extra', ['bad', 'extra'], 'extra.stdout.txt')]
runs = []
for label, argv, filename in cases:
    start = time.monotonic()
    result = subprocess.run([str(binary), *argv], cwd=standalone, env={'PATH': '/nonexistent'}, capture_output=True, timeout=30)
    seconds = time.monotonic() - start
    (out / filename).write_bytes(result.stdout)
    (out / (label + '.stderr.txt')).write_bytes(result.stderr)
    entry = {'case': label, 'arguments': argv, 'exit': result.returncode, 'seconds': seconds,
             'stdout_bytes': len(result.stdout), 'stdout_sha256': hashlib.sha256(result.stdout).hexdigest(),
             'stderr_bytes': len(result.stderr), 'stderr_sha256': hashlib.sha256(result.stderr).hexdigest()}
    if label in ('positive', 'negative'):
        assert result.returncode == 0 and not result.stderr, entry
        actual = [json.loads(line, object_pairs_hook=unique_fields) for line in result.stdout.splitlines()]
        expected = [json.loads(line, object_pairs_hook=unique_fields) for line in (reference / filename).read_bytes().splitlines()]
        assert len(actual) == len(expected)
        for index, (a, b) in enumerate(zip(actual, expected)):
            if index == 0:
                assert list(a) == ['meta'] and list(b) == ['meta']
                entry['actual_exporter'] = a['meta'].pop('exporter')
                entry['reference_exporter'] = b['meta'].pop('exporter')
            assert canonical(a) == canonical(b), (label, index, a, b)
        entry.update({'strict_typed_rows_equal': len(actual), 'metadata_exception': 'only exporter identity',
                      'target_declaration': actual[-1], 'mathematical_check_done_here': False})
    else:
        assert b'New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1' not in result.stdout
        assert b'"thm"' not in result.stdout
        assert '用法'.encode() in result.stdout or result.returncode != 0, entry
        entry['invalid_input_produced_no_witness'] = True
    runs.append(entry)
    print(label, 'exit', result.returncode, 'bytes', len(result.stdout), 'seconds', round(seconds, 3))
for label in ('positive', 'negative'):
    shutil.copyfile(reference / (label + '-nanoda-config.json'), out / (label + '-nanoda-config.json'))
assert [p.name for p in standalone.iterdir()] == ['非零见证']
assert {p: sha(root / p) for p in sources} == sources
assert sha(binary) == binary_sha == sha(args.binary)
receipt = {'scope': '固定非零辅助的独件输出及严格类型对照，数学核验在另份两原器回单',
           'binary': str(args.binary), 'binary_sha256': binary_sha, 'binary_bytes': binary.stat().st_size,
           'source_lock_sha256': sha(args.source_lock), 'sources': sources,
           'standalone': {'cwd_contains_only_binary': True, 'env': {'PATH': '/nonexistent'}, 'runtime_data_files': []},
           'cases': runs, 'sources_unchanged': True, 'binary_unchanged': True,
           'complete_math_verified': False}
(out / '独件回单.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
