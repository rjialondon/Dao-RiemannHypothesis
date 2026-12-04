from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import time
from 项图对应 import verify_graph, structural_name

ap = argparse.ArgumentParser(description='九图独件运行、原图逐字段对应与连接复核；不是数学核验器。')
ap.add_argument('--输出', type=Path, required=True, help='新回单目录，拒绝覆盖')
args = ap.parse_args()
r = Path(__file__).resolve().parents[2]
body = r / '道码-正文'
evidence = body / '证据/单侧界与判据'
prior = body / '证据/半平面六辅'
out = body / '本地产物/单侧界与判据-20261204-定稿'
b = args.输出.resolve()
if b.exists():
    raise SystemExit('拒绝覆盖既有目录：' + str(b))
b.mkdir(parents=True)
single = b / '独件'
single.mkdir()
exe = single / '九图合订'
shutil.copy2(out / '九图合订', exe)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
paths = [body / '源码/新半平面项图篇.dao', body / '源码/项图合订篇.dao',
         body / '源码/单侧界判据合订卷.dao',
         *sorted((body / '源码/半平面辅助').glob('*.dao')),
         *sorted((body / '源码/半平面要件').glob('*.dao'))]
before = {str(p.relative_to(r)): sha(p) for p in paths}
assert len(paths) == 11
compiled = json.loads((out / '九图合订.编译.json').read_text())
assert compiled['exit_code'] == 0 and not compiled['timed_out']
assert sha(exe) == compiled['binary_sha256']
assert before['道码-正文/源码/单侧界判据合订卷.dao'] == compiled['source_sha256']
t = time.monotonic()
p = subprocess.run([str(exe)], cwd=single, env={'PATH': '/nonexistent'}, capture_output=True, timeout=60)
elapsed = time.monotonic() - t
(b / '合订.stdout.json').write_bytes(p.stdout)
assert p.returncode == 0 and not p.stderr, (p.returncode, p.stderr)
reply = json.loads(p.stdout)
assert isinstance(reply, list) and len(reply) == 3 and reply[0] == 0
g = reply[1]
assert g['格式'] == '道码证明合订/1'
graphs = g['图列']
assert len(graphs) == 9
names = ['New.grh', *[f'New.grh._proof_1_{i}' for i in range(1, 7)],
         'New.eventually_primeRemainder_le_rpow', 'New.LFunction_ne_zero_of_primeRemainder_le']
source_paths = [body / '证据/半平面项图/原项闭包.json',
                *[prior / f'原项/辅助{i}.json' for i in range(1, 7)],
                evidence / '原项/最终单侧界.json', evidence / '原项/零点判据.json']
map_paths = [body / '证据/半平面项图/局部编号对照.json',
             *[prior / f'编号/辅助{i}.json' for i in range(1, 7)],
             evidence / '编号/最终单侧界.json', evidence / '编号/零点判据.json']
sources = [json.loads(x.read_text()) for x in source_paths]
maps = [json.loads(x.read_text()) for x in map_paths]
checks = []
for name, graph, source, mapping in zip(names, graphs, sources, maps):
    assert graph['原声明'] == name
    checks.append({'name': name, **verify_graph(graph, source, mapping)})

def key(graph, n):
    return json.dumps(structural_name(graph, n), ensure_ascii=False, separators=(',', ':'))

declkeys = [key(gr, gr['名号']) for gr in graphs]
assert len(set(declkeys)) == 9 and g['声明名键'] == declkeys
decl = {k: i for i, k in enumerate(declkeys)}
internal, external, outside, seenoutside = [], [], [], set()
for i, graph in enumerate(graphs):
    seen = set()
    for row in graph['项表']:
        if row[0] != '常量':
            continue
        name = row[1]
        k = key(graph, name)
        if k in decl:
            target = decl[k]
            assert target != i
            assert len(row[2]) == len(graphs[target]['层参'])
            if name not in seen:
                internal.append([i, name, target])
        else:
            if name not in seen:
                external.append([i, name, k])
            if k not in seenoutside:
                outside.append(k)
                seenoutside.add(k)
        seen.add(name)
assert g['内接'] == internal and len(internal) == 8
assert g['外缺'] == external
assert g['外部名键'] == outside and len(outside) == 617
topo = g['拓扑序']
assert sorted(topo) == list(range(9))
position = {n: i for i, n in enumerate(topo)}
assert all(position[target] < position[source] for source, _, target in internal)
assert '未核' in g['数学核验'] and '非数学通过' in g['数学核验']
expr_union = {}
for src in sources:
    for row in src['expressions']:
        ident = row['ie']
        assert ident not in expr_union or expr_union[ident] == row
        expr_union[ident] = row
assert len(expr_union) == 15994
assert sum(len(x['项表']) for x in graphs) == 20270
ledger = json.loads((evidence / '待迁常量.json').read_text())
assert ledger['external_count'] == 617 and ledger['found_count'] == 625 and ledger['missing_count'] == 0
actual_ids = {maps[i]['names'][row[1]] for i, graph in enumerate(graphs) for row in graph['项表'] if row[0] == '常量'}
assert actual_ids == {x['name_id'] for x in ledger['declarations']}
assert sum(x['internal_this_bundle'] for x in ledger['declarations']) == 8
input_paths = [*source_paths, *map_paths, evidence / '待迁常量.json']
result = {
    'scope': '九份真实证明表达的道码构造与结构合订；不是完整数学核验',
    'sources': before, 'sources_unchanged': all(sha(r / n) == h for n, h in before.items()),
    'correspondence_inputs': {str(x.relative_to(r)): sha(x) for x in input_paths},
    'compiler_sha256': compiled['compiler_sha256'], 'clang_sha256': compiled['clang_sha256'],
    'compile_exit': compiled['exit_code'], 'compile_seconds': compiled['seconds'],
    'compile_timeout_seconds': compiled['timeout_seconds'],
    'binary_sha256': sha(exe), 'binary_bytes': exe.stat().st_size,
    'run_exit': p.returncode, 'run_seconds': elapsed,
    'stdout_bytes': len(p.stdout), 'stdout_sha256': hashlib.sha256(p.stdout).hexdigest(),
    'standalone': {'cwd': '<TMP>/独件', 'env': {'PATH': '/nonexistent'}, 'members': [x.name for x in single.iterdir()]},
    'individual_checks': checks, 'unique_source_expressions': len(expr_union),
    'materialized_graph_expressions': sum(len(x['项表']) for x in graphs),
    'internal_links': internal, 'external_unique_names': len(outside),
    'external_reference_rows': len(external), 'topological_order': topo,
    'structural_tests': '合订实现未改；沿用半平面六辅/结构试卷.stdout.txt的3正6拒，不重写旧成绩',
    'complete_math_verified': False,
    'dynamic_libraries': subprocess.check_output(['/usr/bin/otool', '-L', str(exe)], text=True).replace(str(b), '<TMP>'),
}
assert result['sources_unchanged']
(b / '回单.json').write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({k: result[k] for k in ['compile_exit', 'compile_seconds', 'run_exit', 'run_seconds', 'binary_bytes', 'stdout_bytes', 'unique_source_expressions', 'materialized_graph_expressions', 'external_unique_names', 'external_reference_rows', 'topological_order']}, ensure_ascii=False))
