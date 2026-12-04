#!/usr/bin/env python3
"""Independent read-back: original dependency bytes, exact cone, canonical proof/declaration equality."""
import argparse,hashlib,json
from pathlib import Path

if not __debug__:
    raise SystemExit("本工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。")
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--work',required=True,type=Path)
ap.add_argument('--environment',required=True,type=Path)
ap.add_argument('--graph',required=True,type=Path)
ap.add_argument('--original-helper',required=True,type=Path)
ap.add_argument('--source-lock',required=True,type=Path)
ap.add_argument('--original-export',type=Path)
args=ap.parse_args()
H=args.work.resolve();SRC=args.original_export.resolve() if args.original_export else None;SCRIPTS=Path(__file__).resolve().parent
TARGET='New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1'
ROOTS={'Eq','Zero','OfNat.ofNat','Zero.toOfNat0','False','eq_false','NeZero','NeZero.ne'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def parse(rows):
 n={0:['anonymous']};l={0:['zero']};e={};ds=[]
 for r in rows:
  if 'meta' in r:continue
  if 'in' in r:
   if 'str' in r:v=r['str'];n[r['in']]=n[v['pre']]+[['str',v['str']]]
   else:v=r['num'];n[r['in']]=n[v['pre']]+[['num',v['i']]]
  elif 'il' in r:
   k=next(k for k in r if k!='il');v=r[k]
   l[r['il']]=[k,n[v] if k=='param' else l[v] if k=='succ' else [l[i] for i in v]]
  elif 'ie' in r:e[r['ie']]={k:v for k,v in r.items() if k!='ie'}
  else:ds.append(r)
 return n,l,e,ds

def canonical(data):
 n,l,e,ds=data;cache={}
 def expr(i):
  if i in cache:return cache[i]
  r=e[i];assert len(r)==1;rkeys=set(r);k=next(iter(r));v=r[k]
  expected={'const':{'name','us'},'app':{'fn','arg'},'lam':{'name','type','body','binderInfo'},'forallE':{'name','type','body','binderInfo'},'proj':{'typeName','idx','struct'}}
  if k in expected:assert set(v)==expected[k]
  if k=='sort':z=[k,l[v]]
  elif k=='const':z=[k,n[v['name']],[l[u] for u in v['us']]]
  elif k=='app':z=[k,expr(v['fn']),expr(v['arg'])]
  elif k in ('lam','forallE'):z=[k,n[v['name']],expr(v['type']),expr(v['body']),v['binderInfo']]
  elif k=='proj':z=[k,n[v['typeName']],v['idx'],expr(v['struct'])]
  elif k in ('bvar','natVal','strVal'):z=[k,v]
  else:raise ValueError(r)
  cache[i]=digest(z);return cache[i]
 def decl(x):
  if isinstance(x,list):return [decl(y) for y in x]
  if not isinstance(x,dict):return x
  y={}
  for k,v in x.items():
   if k in ('name','induct','ctor') and type(v) is int:y[k]=n[v]
   elif k in ('all','ctors','levelParams') and isinstance(v,list) and all(type(z) is int for z in v):y[k]=[n[z] for z in v]
   elif k in ('type','value','rhs') and type(v) is int:y[k]=expr(v)
   else:y[k]=decl(v)
  return y
 return [decl(d) for d in ds],expr

adapter=json.loads((H/'adapter-receipt.json').read_text())
env_path=args.environment;env_raw=env_path.read_bytes().splitlines(keepends=True);env=[json.loads(s) for s in env_raw]
assert sha(env_path)==adapter['dependency_sha256']
n,l,e,ds=parse(env);dn={};decl_names=[]
def fullname(i):return '.'.join(str(v) for k,v in n[i][1:])
for i,r in enumerate(ds):
 k=next(iter(r));v=r[k];ids=[z['name'] for z in v['types']+v['ctors']+v['recs']] if k=='inductive' else [v['name']]
 decl_names.append([fullname(z) for z in ids])
 for z in ids:dn[z]=i
assert not any(TARGET in names for names in decl_names)
# Independently trace exact JSON fields, without the upstream slicer's regular expressions.
want=[i for i in dn if fullname(i) in ROOTS];seen_d=set();seen_e=set()
def walk_expr(i):
 if i in seen_e:return
 seen_e.add(i);r=e[i];k=next(iter(r));v=r[k]
 if k=='const':want.append(v['name'])
 elif k=='proj':want.append(v['typeName']);walk_expr(v['struct'])
 elif k=='app':walk_expr(v['fn']);walk_expr(v['arg'])
 elif k in ('forallE','lam'):walk_expr(v['type']);walk_expr(v['body'])
 elif k not in ('sort','bvar','natVal','strVal'):raise ValueError(r)
def walk_roots(x):
 if isinstance(x,list):
  for y in x:walk_roots(y)
 elif isinstance(x,dict):
  for k,v in x.items():
   if k in ('type','value','rhs') and type(v) is int:walk_expr(v)
   else:walk_roots(v)
while want:
 ni=want.pop();assert ni in dn,('missing constant',ni,fullname(ni));di=dn[ni]
 if di in seen_d:continue
 seen_d.add(di);walk_roots(ds[di])
assert seen_d==set(range(len(ds))) and seen_e==set(e)
# Verify each retained dependency byte is an ordered verbatim line of the original prefix.
h=hashlib.sha256();si=0;prefix_bytes=0;prefix_lines=0
if SRC:
 with SRC.open('rb') as f:
  for line in f:
   h.update(line);prefix_bytes+=len(line);prefix_lines+=1
   if si<len(env_raw) and line==env_raw[si]:si+=1
   if si==len(env_raw):break
 assert si==len(env_raw) and prefix_lines==41896
pos=parse([json.loads(s) for s in (H/'actual-daocode.ndjson').open()]);neg=parse([json.loads(s) for s in (H/'bad-proof.ndjson').open()])
ce,_=canonical((n,l,e,ds));cp,_=canonical(pos);cb,_=canonical(neg)
assert cp[:-1]==ce and cb[:-1]==ce
original=args.original_helper;o=json.loads(original.read_text())
o_rows=o['names']+o['levels']+o['expressions']+[o['declaration']]
co,_=canonical(parse(o_rows));assert cp[-1]==co[0]
assert cb[-1]['thm']['type']==cp[-1]['thm']['type'] and cb[-1]['thm']['value']!=cp[-1]['thm']['value']
assert {k:v for k,v in cb[-1]['thm'].items() if k!='value'}=={k:v for k,v in cp[-1]['thm'].items() if k!='value'}
source_lock=json.loads(args.source_lock.read_text());export=source_lock['exports'][0]
current_graph=args.graph;current=json.loads(current_graph.read_text())
assert sha(current_graph)==adapter['source_graph_sha256']
files=[env_path,Path(__file__),original,current_graph,args.source_lock,H/'adapter-receipt.json',H/'actual-daocode.ndjson',H/'bad-proof.ndjson']
receipt={'scope':'Only the one actual DaoCode helper graph under frozen borrowed upstream environment','source_commit':source_lock['source']['commit'],'full_original_export':{'path':str(SRC) if SRC else None,'bytes_observed':SRC.stat().st_size if SRC else None,'locked_sha256':export['uncompressed']['sha256'],'full_hash_recomputed_this_probe':False,'note':'Whole-file hash was verified by prior full-check evidence; when --original-export is given, this probe freshly hashes only the consumed prefix and checks retained dependency bytes.'},'consumed_original_prefix':{'checked':bool(SRC),'lines':prefix_lines,'bytes':prefix_bytes,'sha256':h.hexdigest() if SRC else None,'dependency_records_verbatim_ordered_subset':bool(SRC)},'roots':sorted(ROOTS),'exact_reachable_declaration_records':len(seen_d),'exact_reachable_expression_records':len(seen_e),'declared_names':decl_names,'axioms':[fullname(r['axiom']['name']) for r in ds if 'axiom' in r],'all_borrowed_declarations_preserved_canonically':True,'positive_target_name_type_value_levelParams_all_exactly_match_original':True,'negative_target_type_and_other_declaration_fields_unchanged':True,'negative_target_value_differs':True,'canonical_positive_target':cp[-1],'canonical_negative_target':cb[-1],'files_sha256':{str(p):sha(p) for p in files},'current_graph_sha256':sha(current_graph),'current_graph_count':len(current[1]['图列'])}
(H/'audit-provenance.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k not in ('files_sha256','declared_names','canonical_positive_target','canonical_negative_target')},ensure_ascii=False,indent=2))
