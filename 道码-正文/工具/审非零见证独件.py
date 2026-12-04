#!/usr/bin/env python3
"""Read-back audit; never used by DaoCode construction or execution."""
import argparse,hashlib,json
from pathlib import Path

if not __debug__:
    raise SystemExit("本工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。")
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--environment',required=True,type=Path)
ap.add_argument('--original-helper',required=True,type=Path)
ap.add_argument('--positive',required=True,type=Path)
ap.add_argument('--negative',required=True,type=Path)
ap.add_argument('--output',required=True,type=Path)
a=ap.parse_args()
def norm(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(norm(x).encode()).hexdigest()
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def parse(rr):
 n={0:['anonymous']};l={0:['zero']};e={};ds=[]
 for r in rr:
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
  r=e[i];assert len(r)==1;k=next(iter(r));v=r[k]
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
 return [decl(d) for d in ds]

def bool_count(x):
 if type(x) is bool:return 1
 if isinstance(x,dict):return sum(bool_count(v) for v in x.values())
 if isinstance(x,list):return sum(bool_count(v) for v in x)
 return 0

def uniqueness(rr):
 for number in ('in','il','ie'):
  bodies=[norm({k:v for k,v in r.items() if k!=number}) for r in rr if number in r]
  assert len(set(bodies))==len(bodies),number+' structural duplicate'
  ids=[r[number] for r in rr if number in r]
  start=0 if number=='ie' else 1
  assert ids==list(range(start,start+len(ids))),number+' ids not contiguous'

env=rows(a.environment);pos=rows(a.positive);neg=rows(a.negative)
en=parse(env);pp=parse(pos);nn=parse(neg)
ce=canonical(en);cp=canonical(pp);cn=canonical(nn)
original=json.loads(a.original_helper.read_text())
co=canonical(parse(original['names']+original['levels']+original['expressions']+[original['declaration']]))
assert norm(cp[:-1])==norm(ce) and norm(cn[:-1])==norm(ce)
assert norm(cp[-1])==norm(co[0])
assert cp[-1]['thm']['value']!=cn[-1]['thm']['value']
assert norm({k:v for k,v in cp[-1]['thm'].items() if k!='value'})==norm({k:v for k,v in cn[-1]['thm'].items() if k!='value'})
assert bool_count(env)==bool_count(pos)==bool_count(neg)==43
uniqueness(pos);uniqueness(neg)
receipt={'scope':'one frozen New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1 helper, not a general Lean exporter','canonical_borrowed_declarations_type_strict_equal':True,'canonical_target_equals_fixed_original_name_type_value_levelParams_all':True,'negative_changes_only_target_value_canonically':True,'positive_negative_json_bool_fields':43,'name_level_expr_structural_uniqueness':True,'positive_counts':{'records':len(pos),'names':len(pp[0])-1,'levels':len(pp[1])-1,'expressions':len(pp[2]),'declaration_records':len(pp[3])},'negative_counts':{'records':len(neg),'expressions':len(nn[2])},'canonical_target':cp[-1],'canonical_negative_target':cn[-1],'files_sha256':{str(p):sha(p) for p in [a.environment,a.original_helper,a.positive,a.negative,Path(__file__)]}}
a.output.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k not in ('canonical_target','canonical_negative_target','files_sha256')},ensure_ascii=False,indent=2))
