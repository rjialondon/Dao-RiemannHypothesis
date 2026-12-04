from pathlib import Path
import argparse,hashlib,json,shutil,subprocess,time
from 项图对应 import verify_graph,structural_name

ap=argparse.ArgumentParser(description='检查七份项图与固定原图、合订连接相符；不是数学核验器。')
ap.add_argument('--输出',type=Path,required=True,help='新回单目录，拒绝覆盖')
args=ap.parse_args()
r=Path(__file__).resolve().parents[2]
evidence=r/'道码-正文/证据/半平面六辅'
b=args.输出.resolve()
if b.exists():raise SystemExit('拒绝覆盖既有目录：'+str(b))
b.mkdir(parents=True)
out=r/'道码-正文/本地产物/半平面六辅-20261204'
single=b/'独件';single.mkdir(exist_ok=True)
exe=single/'半平面合订'
shutil.copy2(out/'半平面合订',exe)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[r/'道码-正文/源码/新半平面项图篇.dao',r/'道码-正文/源码/项图合订篇.dao',r/'道码-正文/源码/半平面合订卷.dao',r/'道码-正文/试卷/项图合订.dao',*sorted((r/'道码-正文/源码/半平面辅助').glob('*.dao'))]
before={str(p.relative_to(r)):sha(p) for p in paths}
t=time.monotonic();p=subprocess.run([str(exe)],cwd=single,env={'PATH':'/nonexistent'},capture_output=True,timeout=60);elapsed=time.monotonic()-t
(b/'合订.stdout.json').write_bytes(p.stdout)
assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr)
reply=json.loads(p.stdout);assert len(reply)==3 and reply[0]==0,reply
g=reply[1];assert g['格式']=='道码证明合订/1'
graphs=g['图列'];assert len(graphs)==7
sources=[json.loads((r/'道码-正文/证据/半平面项图/原项闭包.json').read_text())]
maps=[json.loads((r/'道码-正文/证据/半平面项图/局部编号对照.json').read_text())]
for i in range(1,7):
    sources.append(json.loads((evidence/f'原项/辅助{i}.json').read_text()))
    maps.append(json.loads((evidence/f'编号/辅助{i}.json').read_text()))
checks=[]
for i,(graph,source,mapping) in enumerate(zip(graphs,sources,maps)):
    expected='New.grh' if i==0 else f'New.grh._proof_1_{i}'
    assert graph['原声明']==expected
    checks.append({'name':expected,**verify_graph(graph,source,mapping)})

def key(graph,n):return json.dumps(structural_name(graph,n),ensure_ascii=False,separators=(',',':'))
declkeys=[key(gr,gr['名号']) for gr in graphs]
assert len(set(declkeys))==7 and g['声明名键']==declkeys
decl={k:i for i,k in enumerate(declkeys)}
internal=[];external=[];outside=[];seenoutside=set()
for i,graph in enumerate(graphs):
    seen=set()
    for row in graph['项表']:
        if row[0]!='常量':continue
        name=row[1];k=key(graph,name)
        if k in decl:
            target=decl[k];assert target!=i
            assert len(row[2])==len(graphs[target]['层参'])
            if name not in seen:internal.append([i,name,target])
        else:
            if name not in seen:external.append([i,name,k])
            if k not in seenoutside:outside.append(k);seenoutside.add(k)
        seen.add(name)
assert g['内接']==internal and len(internal)==6
assert g['外缺']==external
assert g['外部名键']==outside and len(outside)==348
topo=g['拓扑序'];assert sorted(topo)==list(range(7))
position={n:i for i,n in enumerate(topo)}
assert all(position[target]<position[source] for source,_,target in internal)
assert '未核' in g['数学核验'] and '非数学通过' in g['数学核验']
expr_union={row['ie']:row for src in sources for row in src['expressions']}
assert len(expr_union)==5596
declledger=json.loads((evidence/'待迁常量.json').read_text())
assert declledger['external_count']==348 and declledger['found_count']==354

test=subprocess.run([str(out/'合订试卷')],cwd=single,env={'PATH':'/nonexistent'},capture_output=True,timeout=15)
assert test.returncode==0 and not test.stderr,(test.returncode,test.stderr)
assert len(test.stdout.decode().splitlines())==10
assert '三项合订与六项拒绝通过'.encode() in test.stdout
(b/'结构试卷.stdout.txt').write_bytes(test.stdout)
compile=json.loads((out/'半平面合订.编译.json').read_text())
result={
 'scope':'七份真实证明表达的构造与结构合订；不是完整数学核验',
 'sources':before,'sources_unchanged':all(sha(r/n)==h for n,h in before.items()),
 'compiler_sha256':compile['compiler_sha256'],'clang_sha256':compile['clang_sha256'],
 'compile_exit':compile['exit_code'],'compile_seconds':compile['seconds'],
 'binary_sha256':sha(exe),'binary_bytes':exe.stat().st_size,
 'run_exit':p.returncode,'run_seconds':elapsed,'stdout_bytes':len(p.stdout),'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),
 'standalone':{'cwd':'<TMP>/独件','env':{'PATH':'/nonexistent'},'members':[x.name for x in single.iterdir()]},
 'individual_checks':checks,'unique_source_expressions':len(expr_union),'materialized_graph_expressions':sum(len(x['项表']) for x in graphs),
 'internal_links':internal,'external_unique_names':len(outside),'external_reference_rows':len(external),'topological_order':topo,
 'structural_tests':{'exit_code':test.returncode,'positive':3,'negative':6,'stdout':test.stdout.decode()},
 'complete_math_verified':False,
 'dynamic_libraries':subprocess.check_output(['/usr/bin/otool','-L',str(exe)],text=True).replace(str(b),'<TMP>'),
}
assert result['sources_unchanged']
(b/'回单.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['compile_exit','compile_seconds','run_exit','run_seconds','binary_bytes','stdout_bytes','unique_source_expressions','materialized_graph_expressions','external_unique_names','external_reference_rows','topological_order']},ensure_ascii=False))
