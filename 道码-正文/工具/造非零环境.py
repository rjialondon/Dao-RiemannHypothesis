#!/usr/bin/env python3
"""Build-time only: preserve real dependency rows as DaoCode value literals.
No target graph, transformed witness, Lean, or original target declaration is read.
"""
import argparse,json,hashlib,shutil
from pathlib import Path

if not __debug__:
    raise SystemExit("本工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。")
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--environment',required=True,type=Path)
ap.add_argument('--graph-source',required=True,type=Path,help='original DaoCode helper, recorded for provenance; never parsed or converted')
ap.add_argument('--output-dir',required=True,type=Path)
ap.add_argument('--copy-graph',action='store_true',help='local isolated experiment only; installed build may import original helper directly')
a=ap.parse_args()
ROOT=a.output_dir.resolve();ROOT.mkdir(parents=True,exist_ok=False)
ENV=a.environment.resolve(strict=True)
SOURCE=a.graph_source.resolve(strict=True)
TARGET='New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def literal(x):
    if isinstance(x,str):
        assert not any(ord(c)<32 for c in x),repr(x)
        return json.dumps(x,ensure_ascii=False)
    if isinstance(x,bool):raise TypeError('bool requires explicit tagged value')
    if isinstance(x,int):return str(x)
    raise TypeError(x)
def check_input(x):
    if isinstance(x,dict):
        assert '静态布尔值' not in x,'reserved bool marker collision'
        for y in x.values():check_input(y)
    elif isinstance(x,list):
        for y in x:check_input(y)
    elif isinstance(x,str):
        assert not any(ord(c)<32 for c in x),'control characters outside this local emitter scope'
rows=[]
for line in ENV.read_text().splitlines():
    r=json.loads(line)
    check_input(r)
    if 'in' in r:
        i=r['in'];tag=next(k for k in r if k!='in');v=r[tag]
        rows.append([tag,i,v['pre'],v['str' if tag=='str' else 'i']])
    elif 'il' in r:rows.append(['il',r['il'],{k:v for k,v in r.items() if k!='il'}])
    elif 'ie' in r:rows.append(['ie',r['ie'],{k:v for k,v in r.items() if k!='ie'}])
    else:rows.append(['记录',0,r])
assert TARGET not in ENV.read_text()
lines=['震 篇首 展','# 仅构建阶段从锁定依赖切片生成；原编号、声明种类与全部字段逐值保留。']
serial=0
def build(x):
    global serial
    if isinstance(x,bool):x={"静态布尔值":int(x)}
    if not isinstance(x,(list,dict)):return literal(x)
    name=f'值{serial}';serial+=1
    if isinstance(x,list):
        vals=[build(v) for v in x]
        lines.append('    小畜 '+literal(name)+(' '+' '.join(vals) if vals else ''))
    else:
        vals=[(k,build(v)) for k,v in sorted(x.items())]
        if not vals:lines.append('    坎籍 '+literal(name))
        for k,v in vals:lines.append('    坎籍 '+literal(name)+' '+literal(k)+' '+v)
    return name
chunks=[]
for start in range(0,len(rows),80):
    fun=f'依赖原值段{start//80+1}';chunks.append(fun)
    lines.append(f'益 "{fun}" {{');lines.append('    小畜 "果"')
    for r in rows[start:start+80]:
        value=build(r);lines.append('    小畜 "果" '+value)
    lines.append('}')
lines.append('益 "冻结依赖原值" {');lines.append('    小畜 "果"')
for fun in chunks:
    lines.append(f'    召 {fun} = "段"')
    lines.append('    巽 段 "行" { 小畜 "果" 行 }')
lines+=['}','艮 篇终','']
(ROOT/'冻结依赖原值篇.dao').write_text('\n'.join(lines))
if a.copy_graph:shutil.copyfile(SOURCE,ROOT/'非零化简辅助项图篇.dao')
lock={'environment':{'path':str(ENV),'sha256':sha(ENV),'rows':len(rows),'meaning':'real upstream dependency records, original sparse Expr ids; no target body'},'target_graph_source':{'path':str(SOURCE),'sha256':sha(SOURCE),'copied_to':'非零化简辅助项图篇.dao' if a.copy_graph else None},'generated_environment':{'path':'冻结依赖原值篇.dao','sha256':sha(ROOT/'冻结依赖原值篇.dao')},'generator':{'path':Path(__file__).name,'sha256':sha(Path(__file__))},'runtime_inputs':'optional bad flag only; no files/JSON input; source graph constructed by original DaoCode 益'}
(ROOT/'source-lock.json').write_text(json.dumps(lock,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'rows':len(rows),'source_lines':len(lines),'source_bytes':(ROOT/'冻结依赖原值篇.dao').stat().st_size},ensure_ascii=False))
