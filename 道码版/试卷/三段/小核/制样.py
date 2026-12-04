from pathlib import Path
import json
r=Path(__file__).parent
S=lambda n:['sort',n]
V=lambda n:['var',n]
P=lambda a,b:['pi',a,b]
L=lambda a,b:['lam',a,b]
C=lambda n,us=[]:['const',n,us]
A=lambda a,b:['app',a,b]
idT=P(S(0),P(V(0),V(1)));idV=L(S(0),L(V(0),V(0)))
env={'D':['def',S(1),S(0)],'T':['def',S(0),idT],'H':['thm',idT,idV],'O':['opaque',idT,idV],'Z':['opaque',S(1),S(0)]}
cases=[]
def put(name,entry,args,code,value=None):cases.append(dict(name=name,entry=entry,args=args,code=code,value=value))
put('define-prop','核声明有境',[S(1),S(0),{}],0,S(1))
put('define-identity-proposition','核声明有境',[S(0),idT,{}],0,S(0))
put('use-definition-type-alias','核定理有境',[C('T'),idV,env],0,idT)
put('use-theorem','核定理有境',[idT,C('H'),env],0,idT)
put('use-opaque-proof','核定理有境',[idT,C('O'),env],0,idT)
put('def-delta','弱头有境',[C('D'),0,100,env],0,S(0))
put('thm-delta','弱头有境',[C('H'),0,100,env],0,idV)
put('opaque-stays','弱头有境',[C('O'),0,100,env],0,C('O'))
put('opaque-type-not-definition','等型有境',[C('Z'),S(0),[],0,1000,env],0,0)
put('opaque-binding-domain','核声明有境',[P(C('Z'),C('Z')),L(C('Z'),V(0)),env],0,P(C('Z'),C('Z')))
put('unknown-constant','核声明有境',[S(1),C('MISSING'),env],1)
put('self-not-in-environment','核定理有境',[idT,C('Self'),env],1)
put('wrong-const-type','核声明有境',[S(0),C('D'),env],1)
put('constant-shift','移位',[C('D'),3,0,0,100],0,C('D'))
put('constant-substitute','代入',[C('D'),S(1),0,0,100],0,C('D'))
put('delta-with-too-small-budget','弱头有境',[C('D'),0,2,env],3)
put('delta-exact-budget','弱头有境',[C('D'),0,3,env],0,S(0))
put('opaque-equals-self','等型有境',[C('Z'),C('Z'),[],0,100,env],0,1)
put('constant-empty-env-old-entry','核定理',[idT,C('H')],1)
put('unused-layer-args-shape','查项',[C('D',[1,2]),0],0,1)
put('used-layer-args-infer','核声明有境',[S(1),C('D',[0]),env],1)
put('used-layer-args-delta','弱头有境',[C('D',[0]),0,100,env],1)
put('bad-name-shape','查项',[['const',2,[]],0],4)
put('bad-empty-name-shape','查项',[['const','',[]],0],4)
put('bad-layer-list-shape','查项',[['const','D',0],0],4)
put('bad-layer-element-shape','查项',[C('D',['x']),0],4)
put('negative-layer-shape','查项',[C('D',[-1]),0],4)
put('layer-over-cap','查项',[C('D',[33]),0],3)
put('bad-const-arity','查项',[['const','D'],0],4)
put('missing-in-discarded-arg','核声明有境',[S(1),A(L(S(1),S(0)),C('Missing')),env],1)
cycle={'X':['def',S(1),C('X')]}
put('malformed-private-cycle-bounded','弱头有境',[C('X'),0,1000,cycle],3)
put('theorem-not-prop','核定理有境',[S(1),C('D'),env],1)
# Non-Prop eta over an opaque function.
fenv=dict(env);fenv['F']=['opaque',P(S(0),S(0)),L(S(0),V(0))]
put('opaque-function-eta','等型有境',[C('F'),L(S(0),A(C('F'),V(0))),[],0,1000,fenv],0,1)
# Global closed body must remain closed when delta unfolds below a local binder.
put('delta-under-shadowing','核声明有境',[P(S(1),S(1)),L(S(1),C('D')),env],0,P(S(1),S(1)))
lines=['震 卷首 展','家人 "核" "../../../源码/核验/小核.dao"']
for e in sorted(set(c['entry'] for c in cases)):lines.append(f'离 "{e}" 核 "{e}"')
n=0
def emit(x):
 global n
 if isinstance(x,str):return json.dumps(x,ensure_ascii=False)
 if isinstance(x,int):return str(x)
 if isinstance(x,list):
  a=[emit(v) for v in x];n+=1;k=f'项{n}';lines.append('小畜 '+json.dumps(k,ensure_ascii=False)+(' '+' '.join(a) if a else ''));return k
 if isinstance(x,dict):
  n+=1;k=f'境{n}';lines.append(f'坎籍 "{k}"')
  for key,v in x.items():
   a=emit(v);lines.append(f'坎籍 "{k}" {json.dumps(key,ensure_ascii=False)} {a}')
  return k
 raise ValueError(x)
for c in cases:
 args=[emit(x) for x in c['args']]
 lines.append('召 '+c['entry']+' '+' '.join(args)+' = "回"')
 lines.extend(['召 "文" 【山火贲卦】 序列化 回','兑 文'])
lines.append('艮 卷终')
(r/'常量.dao').write_text('\n'.join(lines)+'\n')
(r/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
print(len(cases))
