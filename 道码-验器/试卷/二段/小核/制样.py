"""离线制样：只构造预定的26个输入及独立期望，不执行证明核验。"""
from pathlib import Path
import json
r=Path(__file__).parent
S=lambda n:('sort',n)
V=lambda n:('var',n)
Pi=lambda n,a,b:('pi',n,a,b)
L=lambda n,a,b:('lam',n,a,b)
A=lambda f,x:('app',f,x)
Let=lambda n,t,v,b:('let',n,t,v,b)
P=S(0);T=S(1)
def lower(x,ctx=()):
 tag=x[0]
 if tag=='sort':return [tag,x[1]]
 if tag=='var':return [tag,ctx[::-1].index(x[1])]
 if tag in ('pi','lam'):return [tag,lower(x[2],ctx),lower(x[3],ctx+(x[1],))]
 if tag=='app':return [tag,lower(x[1],ctx),lower(x[2],ctx)]
 if tag=='let':return [tag,lower(x[2],ctx),lower(x[3],ctx),lower(x[4],ctx+(x[1],))]
def wrap(binders,body,tag):
 for n,t in reversed(binders):body=(Pi if tag=='pi' else L)(n,t,body)
 return body
cases=[]
def put(name,binders,goal,proof,code):
 cases.append(dict(name=name,entry='核定理',args=[lower(wrap(binders,goal,'pi')),lower(wrap(binders,proof,'lam'))],code=code))
b=[('p',P),('h',V('p'))]
put('beta-identity',b,V('p'),A(L('x',V('p'),V('x')),V('h')),0)
put('capture-inner-lambda',b,Pi('y',V('p'),V('p')),A(L('x',V('p'),L('y',V('p'),V('x'))),V('h')),0)
put('capture-two-apps',b,V('p'),A(A(L('x',V('p'),L('y',V('p'),V('x'))),V('h')),V('h')),0)
put('wrong-argument',b,V('p'),A(L('x',V('p'),V('x')),P),1)
put('non-function',b,V('p'),A(V('h'),V('h')),1)
put('let-local-type-alias',b,V('p'),Let('q',P,V('p'),A(L('x',V('q'),V('x')),V('h'))),0)
put('unused-bad-let-value',b,V('p'),Let('x',V('p'),V('p'),V('h')),1)
put('let-bad-annotation',b,V('p'),Let('x',V('h'),V('h'),V('h')),1)
put('let-function',b,V('p'),Let('f',Pi('x',V('p'),V('p')),L('x',V('p'),V('x')),A(V('f'),V('h'))),0)
put('nested-let-values',b,V('p'),Let('x',V('p'),V('h'),Let('y',V('p'),V('x'),V('y'))),0)
put('beta-in-declared-type',b,A(L('q',P,V('q')),V('p')),V('h'),0)
put('let-in-declared-type',b,Let('q',P,V('p'),V('q')),V('h'),0)
b=[('A',T),('x',V('A'))]
# Final theorem is implication-shaped on arbitrary A so its type may not be Prop.
# Add p/h result to test generic higher universe application inside a Prop proof.
b=[('A',T),('x',V('A')),('p',P),('F',Pi('y',V('A'),V('p')))]
poly=L('B',T,L('y',V('B'),V('y')))
put('dependent-type-substitution',b,V('p'),A(V('F'),A(A(poly,V('A')),V('x'))),0)
# Proof irrelevance in arguments to a proposition family.
b=[('p',P),('h1',V('p')),('h2',V('p')),('F',Pi('x',V('p'),P)),('z',A(V('F'),V('h1')))]
put('proof-irrelevance',b,A(V('F'),V('h2')),V('z'),0)
b=[('p',P),('h1',V('p')),('h2',V('p')),('F',Pi('x',V('p'),P)),('G',Pi('x',V('p'),P)),('z',A(V('F'),V('h1')))]
put('proof-irrelevance-not-all-propositions',b,A(V('G'),V('h2')),V('z'),1)
# Eta at a non-Prop function type (A:Type), to avoid proof_irrel hiding it.
fn=Pi('x',V('A'),V('A'));eta=L('x',V('A'),A(V('f'),V('x')))
b=[('A',T),('f',fn),('P',Pi('g',fn,P)),('h',A(V('P'),V('f')))]
put('eta-right',b,A(V('P'),eta),V('h'),0)
b=[('A',T),('f',fn),('P',Pi('g',fn,P)),('h',A(V('P'),eta))]
put('eta-left',b,A(V('P'),V('f')),V('h'),0)
b=[('A',T),('f',fn),('g',fn),('P',Pi('g',fn,P)),('h',A(V('P'),V('f')))]
put('eta-wrong-function',b,A(V('P'),L('x',V('A'),A(V('g'),V('x')))),V('h'),1)
# Distinct proofs of distinct propositions must not equate even though both inhabit Prop.
b=[('p',P),('q',P),('hp',V('p')),('hq',V('q'))]
put('distinct-proposition-proof',b,V('p'),V('hq'),1)
# App's type must be reduced to Pi, and its argument must be checked before beta.
b=[('p',P),('h',V('p'))]
put('unused-bad-app-argument',b,V('p'),A(L('x',V('p'),V('h')),P),1)
cases.append(dict(name='substitution-capture',entry='代入',args=[['lam',['var',1],['var',1]],['var',0],0,0,1000],code=0,value=['lam',['var',0],['var',1]]))
cases.append(dict(name='substitution-lowering',entry='代入',args=[['app',['var',2],['var',0]],['var',4],0,0,1000],code=0,value=['app',['var',1],['var',4]]))
cases.append(dict(name='substitution-let-cutoff',entry='代入',args=[['let',['var',0],['var',0],['var',1]],['var',2],0,0,1000],code=0,value=['let',['var',2],['var',2],['var',3]]))
cases.append(dict(name='weakhead-budget',entry='弱头',args=[['sort',0],0,0],code=3))
cases.append(dict(name='substitution-budget',entry='代入',args=[['var',0],['sort',0],0,0,0],code=3))
cases.append(dict(name='equality-budget',entry='等型',args=[['sort',0],['sort',0],[],0,0],code=3))
(r/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2)+'\n')
lines=['震 卷首 展','家人 "核" "../../../源码/核验/小核.dao"']
for entry in sorted({c['entry'] for c in cases}):lines.append(f'离 "{entry}" 核 "{entry}"')
i=0
def emit(x):
 global i
 if isinstance(x,list):
  terms=[emit(t) for t in x];i+=1;n='项'+str(i);lines.append(f'小畜 "{n}"'+(' '+' '.join(terms) if terms else ''));return n
 return json.dumps(x,ensure_ascii=False)
for c in cases:
 args=[emit(t) for t in c['args']];lines+=['召 '+c['entry']+' '+' '.join(args)+' = "回"','召 "文" 【山火贲卦】 序列化 回','兑 文']
lines.append('艮 卷终');(r/'六形.dao').write_text('\n'.join(lines)+'\n')

# 预期来自上面手列的 code/value；不读取任何运行回单。
expected=[]
for case in cases:
 arity=3 if case['entry'] in ('核声明','核定理') else 4
 item=dict(name=case['name'],entry=case['entry'],code=case['code'],arity=arity,inferred=case.get('value'))
 if arity==4:
  item['remaining_steps_max']=case['args'][-1]
  if case['args'][-1]==0:item['remaining_steps']=0
 expected.append(item)
(r/'预期.json').write_text(json.dumps(expected,ensure_ascii=False,indent=2)+'\n')
print(f'{len(cases)} 个六形定向题；预期取手列 code/value，未读取回单')
