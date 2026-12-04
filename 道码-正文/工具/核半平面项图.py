from pathlib import Path
import argparse, copy, hashlib, json, shutil, subprocess, time

ap=argparse.ArgumentParser(description='只核道码生成项图与固定源图的对应；不是数学核验器。')
ap.add_argument('--输出',type=Path,required=True,help='新回单目录；拒绝覆盖')
args=ap.parse_args()
root=Path(__file__).resolve().parents[2]
evidence=root/'道码-正文/证据/半平面项图'
base=args.输出.resolve()
if base.exists():raise SystemExit('拒绝覆盖既有目录：'+str(base))
base.mkdir(parents=True)
source=json.loads((evidence/'原项闭包.json').read_text())
mapping=json.loads((evidence/'局部编号对照.json').read_text())
standalone=base/'独件';standalone.mkdir()
binary=standalone/'半平面项图'
original=root/'道码-正文/本地产物/半平面项图-20261204-定稿/半平面项图'
shutil.copy2(original,binary)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source_files={str(p.relative_to(root)):sha(p) for p in [root/'道码-正文/源码/新半平面项图篇.dao',root/'道码-正文/源码/半平面项图卷.dao']}
t=time.monotonic()
p=subprocess.run([str(binary)],cwd=standalone,env={'PATH':'/nonexistent'},capture_output=True,timeout=30)
assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr)
elapsed=time.monotonic()-t
(base/'项图.stdout.json').write_bytes(p.stdout)
g=json.loads(p.stdout)

# Independent inverse mapping: reconstruct exact original fields from runtime graph,
# then compare every record, not a rendered-name or flattened-level approximation.
N=mapping['names'];L=mapping['levels'];E=mapping['expressions']
expect_names={r['in']:r for r in source['names']}
expect_levels={r['il']:r for r in source['levels']}
expect_expr={r['ie']:r for r in source['expressions']}
def check_graph(graph):
    assert graph['格式']=='道码证明项图/1'
    assert graph['名表'][0]==['匿名'] and graph['层表'][0]==['零层']
    assert len(graph['名表'])==len(N) and len(graph['层表'])==len(L) and len(graph['项表'])==len(E)
    d=source['declaration']['thm']
    assert graph['原声明']=='New.grh' and N[graph['名号']]==d['name']
    assert graph['声明种']=='thm' and [N[i] for i in graph['同组']]==d['all']
    assert E[graph['型号']]==d['type'] and E[graph['证号']]==d['value']
    assert [N[i] for i in graph['层参']]==d['levelParams']
    for local,row in enumerate(graph['名表'][1:],1):
        tag,pre,value=row;assert 0<=pre<local
        if tag=='字名':old={'in':N[local],'str':{'pre':N[pre],'str':value}}
        elif tag=='数名':old={'in':N[local],'num':{'pre':N[pre],'i':value}}
        else:raise AssertionError(row)
        assert old==expect_names[N[local]],(local,old)
    for local,row in enumerate(graph['层表'][1:],1):
        tag,pre=row;assert tag=='后继层' and 0<=pre<local
        assert {'il':L[local],'succ':L[pre]}==expect_levels[L[local]]
    direct=set()
    for local,row in enumerate(graph['项表']):
        tag=row[0];old={'ie':E[local]}
        child=[]
        if tag=='绑定':assert len(row)==2;old['bvar']=row[1]
        elif tag=='宇宙':assert len(row)==2;old['sort']=L[row[1]]
        elif tag=='自然字面':assert len(row)==2 and type(row[1]) is str;old['natVal']=row[1]
        elif tag=='常量':
            assert len(row)==3;old['const']={'name':N[row[1]],'us':[L[u] for u in row[2]]};direct.add(N[row[1]])
        elif tag=='应用':
            assert len(row)==3;child=row[1:];old['app']={'fn':E[row[1]],'arg':E[row[2]]}
        elif tag in ('抽象','全称'):
            assert len(row)==5;child=row[2:4]
            old['lam' if tag=='抽象' else 'forallE']={'name':N[row[1]],'type':E[row[2]],'body':E[row[3]],'binderInfo':row[4]}
        elif tag=='局部':
            assert len(row)==6 and row[5] in (0,1);child=row[2:5]
            old['letE']={'name':N[row[1]],'type':E[row[2]],'value':E[row[3]],'body':E[row[4]],'nondep':bool(row[5])}
        else:raise AssertionError(row)
        assert all(type(c) is int and 0<=c<local for c in child),(local,child)
        assert old==expect_expr[E[local]],(local,old,expect_expr[E[local]])
    assert direct==set(N[i] for i in graph['待迁常量'])==set(c['id'] for c in source['constant_dependencies'])
    assert d['name'] not in direct
    assert graph['数学核验']=='未核：声明环境及辅助证明待迁'
check_graph(g)

# Four distinctive corruptions must be detected by complete correspondence check.
mutations=[]
def rejects(label,graph):
    try:check_graph(graph)
    except (AssertionError,IndexError,KeyError,TypeError):mutations.append(label);return
    raise AssertionError('undetected corruption: '+label)
bad=copy.deepcopy(g);bad['项表'][bad['证号']][4]='instImplicit';rejects('外层绑定身份改变',bad)
bad=copy.deepcopy(g);bad['项表'][bad['证号']][3]=bad['证号'];rejects('回指自己',bad)
bad=copy.deepcopy(g);bad['待迁常量']=bad['待迁常量'][:-1];rejects('漏一个待迁常量',bad)
bad=copy.deepcopy(g)
for row in bad['项表']:
    if row[0]=='自然字面' and row[1]=='9240':row[1]='9241';break
rejects('自然数字面改变',bad)
compile_receipt=json.loads((Path(str(original)+'.编译.json')).read_text())
result={
 'scope':'New.grh本体表达迁写、构造运行和全字段对应；完整数学核验未做',
 'source_sha256':source_files,
 'sources_unchanged':all(sha(root/n)==h for n,h in source_files.items()),
 'compiler_sha256':compile_receipt['compiler_sha256'],
 'clang_sha256':compile_receipt['clang_sha256'],
 'compile_exit':compile_receipt['exit_code'],
 'compile_seconds':compile_receipt['seconds'],
 'binary_sha256':sha(binary),'binary_bytes':binary.stat().st_size,
 'run_exit':p.returncode,'run_seconds':elapsed,'stdout_bytes':len(p.stdout),'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),
 'env':{'PATH':'/nonexistent'},'directory_members':[z.name for z in standalone.iterdir()],
 'graph':{'names':len(N),'levels':len(L),'expressions':len(E),'direct_constants':len(g['待迁常量']),'exact_source_correspondence':True,'mutation_checks_rejected':mutations},
 'complete_math_verified':False,
 'source_helpers_remaining':[c for c in source['constant_dependencies'] if c['name'].startswith('New.grh._proof_')],
 'dynamic_libraries':subprocess.check_output(['/usr/bin/otool','-L',str(binary)],text=True).replace(str(base),'<TMP>')
}
assert result['sources_unchanged']
(base/'回单.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['compile_exit','compile_seconds','run_exit','run_seconds','binary_bytes','stdout_bytes','graph']},ensure_ascii=False))
