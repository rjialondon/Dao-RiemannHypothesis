#!/usr/bin/env python3
"""Independent handwritten proof fixtures only; no proof inference or implementation."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent
Z=('zero',)
def U(x):return ('succ',x)
def S(u=Z):return ('sort',u)
def V(n):return ('var',n)
def B(i):return ('raw-bvar',i)
def P(n,t,b):return ('forallE',n,t,b)
def L(n,t,b):return ('lam',n,t,b)
def A(f,x):return ('app',f,x)
def E(n,t,v,b,nondep=False):return ('letE',n,t,v,b,nondep)
def C(n,us=()):return ('const',n,tuple(us))
def fold(kind,bs,body):
 for n,t in reversed(bs):body=kind(n,t,body)
 return body
I=P('p',S(),P('h',V('p'),V('p')))
IP=L('p',S(),L('h',V('p'),V('h')))
T=S(U(Z))
class Builder:
 def __init__(self):
  self.rows=[{'meta':{'exporter':{'name':'independent-const-fixtures','version':'1.0.0'},'format':{'version':'3.1.0'},'lean':{'version':'not-generated-by-Lean','githash':'not-applicable'}}}]
  self.ns={};self.ls={Z:0};self.es={};self.decls=0
 def name(self,n):
  n=(n,) if isinstance(n,str) else n
  if not n:return 0
  if n not in self.ns:
   pre=self.name(n[:-1]);i=len(self.ns)+1;self.ns[n]=i;self.rows.append({'in':i,'str':{'pre':pre,'str':n[-1]}})
  return self.ns[n]
 def level(self,l):
  if l in self.ls:return self.ls[l]
  v=self.level(l[1]);i=len(self.ls);self.ls[l]=i;self.rows.append({'il':i,'succ':v});return i
 def expr(self,n,env=()):
  t=n[0]
  if t=='sort':p=self.level(n[1])
  elif t=='var':t='bvar';p=env[::-1].index(n[1])
  elif t=='raw-bvar':t='bvar';p=n[1]
  elif t=='const':p={'name':self.name(n[1]),'us':[self.level(u) for u in n[2]]}
  elif t in ('lam','forallE'):
   name=self.name(n[1]);ty=self.expr(n[2],env);body=self.expr(n[3],env+(n[1],));p={'name':name,'type':ty,'body':body,'binderInfo':'default'}
  elif t=='app':p={'fn':self.expr(n[1],env),'arg':self.expr(n[2],env)}
  elif t=='letE':
   name=self.name(n[1]);ty=self.expr(n[2],env);value=self.expr(n[3],env);body=self.expr(n[4],env+(n[1],));p={'name':name,'type':ty,'value':value,'body':body,'nondep':n[5]}
  else:raise ValueError(n)
  key=(t,json.dumps(p,sort_keys=True))
  if key not in self.es:
   i=len(self.es);self.es[key]=i;self.rows.append({'ie':i,t:p})
  return self.es[key]
 def decl(self,kind,n,ty,value,**extra):
  name=self.name(n);typ=self.expr(ty);val=self.expr(value)
  rec={'name':name,'levelParams':[],'type':typ,'value':val}
  if kind=='def':rec.update(hints={'regular':1},safety='safe')
  if kind=='opaque':rec['isUnsafe']=False
  rec.update(extra);self.rows.append({kind:rec});self.decls+=1
 def theorem(self,n,ty=I,value=IP):self.decl('thm',n,ty,value)
 def definition(self,n,ty=I,value=IP,**extra):self.decl('def',n,ty,value,**extra)
 def opaque(self,n,ty=I,value=IP,**extra):self.decl('opaque',n,ty,value,**extra)
cases=[]
def put(name,status,purpose,fn,original=None):
 b=Builder();fn(b)
 raw=''.join(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n' for row in b.rows).encode()
 d=R/'fixtures';d.mkdir(exist_ok=True);p=d/(name+'.jsonl');p.write_bytes(raw)
 orig=original or ({'rust':[0],'lean':[0]} if status=='accepted' else {'rust':[1,101],'lean':[1]})
 cases.append(dict(name=name,fixture='fixtures/'+p.name,sha256=hashlib.sha256(raw).hexdigest(),expected=status,expected_checked=b.decls if status=='accepted' else None,purpose=purpose,expected_original_exit=orig,classification='semantic-positive' if status=='accepted' else ('semantic-negative' if status=='invalid' else 'input-or-support-boundary')))
put('01-definition-proof-reference','accepted','定义恒等证明后用常量核验下一条定理。',lambda b:(b.definition('id'),b.theorem('use',I,C('id'))))
put('02-definition-type-alias','accepted','Prop别名的δ展开使绑定域可见。',lambda b:(b.definition('PropAlias',T,S()),b.theorem('use',P('p',C('PropAlias'),P('h',V('p'),V('p'))),IP)))
put('03-proposition-alias','accepted','定义命题别名，声明型展开后与证明型一致。',lambda b:(b.definition('Goal',S(),I),b.theorem('use',C('Goal'),IP)))
put('04-theorem-reference','accepted','已核验定理成为可引用常量。',lambda b:(b.theorem('id'),b.theorem('use',I,C('id'))))
put('05-theorem-application','accepted','已核验定理常量接受两实参，绑定仍正确。',lambda b:(b.theorem('id'),b.theorem('use',I,L('p',S(),L('h',V('p'),A(A(C('id'),V('p')),V('h')))))))
put('06-definition-function-application','accepted','透明定义作为应用函数。',lambda b:(b.definition('id'),b.theorem('use',I,L('p',S(),L('h',V('p'),A(A(C('id'),V('p')),V('h')))))))
def chain_types(b):
 b.definition('A0',T,S())
 for i in range(1,8):b.definition('A'+str(i),T,C('A'+str(i-1)))
 b.theorem('use',P('p',C('A7'),P('h',V('p'),V('p'))),IP)
put('07-type-alias-chain','accepted','八级类型别名依次δ展开，不能只展开一次。',chain_types)
def chain_proofs(b):
 b.theorem('p0')
 for i in range(1,8):b.theorem('p'+str(i),I,C('p'+str(i-1)))
put('08-theorem-chain','accepted','八条前序定理链闭合。',chain_proofs)
put('09-prefix-names','accepted','同尾不同前缀名称不得相撞。',lambda b:(b.definition(('A','id')),b.definition(('B','id')),b.theorem('use',I,C(('A','id')))))
put('10-dot-name-not-path','accepted','单段a.b和两段a/b不同名，应允许两声明。',lambda b:(b.definition('a.b'),b.definition(('a','b')),b.theorem('use',I,C('a.b'))))
put('11-unicode-constant-name','accepted','中文及非ASCII名称保持确切结构。',lambda b:(b.definition(('道','恒等🌧')),b.theorem(('证','续用'),I,C(('道','恒等🌧')))))
put('12-empty-name-component','accepted','空字符串名称分量仍是有结构的名字，不等于匿名根。',lambda b:(b.definition(('',)),b.theorem('use',I,C(('',)))))
put('13-unused-unknown-constant','accepted','未用的Const节点不要求对应声明存在。',lambda b:(b.expr(C('missing')),b.theorem('use')))
put('14-const-node-before-definition','accepted','Const节点先建立，真正使用时定义已在前序环境。',lambda b:(b.expr(C('id')),b.definition('id'),b.theorem('use',I,C('id'))))
put('15-used-unknown-constant','invalid','真正使用未定义常量必须拒绝。',lambda b:b.theorem('use',I,C('missing')))
put('16-self-value','invalid','声明不可在自己的值中借用自身。',lambda b:b.definition('self',I,C('self')))
put('17-self-type','invalid','声明不可在自己的类型中引用自身。',lambda b:b.definition('self',C('self'),IP))
put('18-forward-value','invalid','后面才有定义不能救前面声明的值。',lambda b:(b.theorem('use',I,C('later')),b.definition('later')))
put('19-forward-type','invalid','后面才有的命题别名不能救前面声明的类型。',lambda b:(b.theorem('use',C('Goal'),IP),b.definition('Goal',S(),I)))
put('20-two-declaration-cycle','invalid','两条定义相互引用不能使环境闭合。',lambda b:(b.definition('left',I,C('right')),b.definition('right',I,C('left'))))
put('21-duplicate-definition','invalid','同名定义不能重复安装或覆写。',lambda b:(b.definition('same'),b.definition('same')))
put('22-duplicate-cross-kind','invalid','定理与定义共用声明名空间，不能同名。',lambda b:(b.theorem('same'),b.definition('same')))
def duplicate_name_id(b):
 b.definition('same');i=len(b.ns)+1;b.rows.append({'in':i,'str':{'pre':0,'str':'same'}})
 b.rows.append({'thm':{'name':i,'levelParams':[],'type':b.expr(I),'value':b.expr(IP)}});b.decls+=1
put('23-equivalent-name-different-id','input-error','相同结构的新名字ID不能绕开重复声明；nanoda先因重复名称记录拒绝。',duplicate_name_id,{'rust':[2],'lean':[1]})
put('24-definition-wrong-value','invalid','定义的值必须与声明型一致。',lambda b:b.definition('bad',I,S()))
put('25-opaque-witness-reference','accepted','opaque见证核过后，常量类型可以给后续定理使用。',lambda b:(b.opaque('hidden'),b.theorem('use',I,C('hidden'))))
put('26-opaque-type-no-unfold','invalid','真正opaque不能拿其私藏值作定义等价。',lambda b:(b.opaque('PropAlias',T,S()),b.theorem('use',P('p',C('PropAlias'),P('h',V('p'),V('p'))),IP)))
put('27-opaque-nonprop','accepted','opaque允许非Prop声明，见证仍需核验。',lambda b:b.opaque('hiddenProp',T,S()))
put('28-opaque-wrong-value','invalid','opaque并非免检公理，错误见证应拒绝。',lambda b:b.opaque('bad',I,S()))
put('29-definition-opaque-hint','accepted','def的opaque提示只影响策略，不等同opaque声明。',lambda b:(b.definition('PropAlias',T,S(),hints='opaque'),b.theorem('use',P('p',C('PropAlias'),P('h',V('p'),V('p'))),IP)))
put('30-definition-abbrev-hint','accepted','abbrev提示的透明定义可展开。',lambda b:(b.definition('PropAlias',T,S(),hints='abbrev'),b.theorem('use',P('p',C('PropAlias'),P('h',V('p'),V('p'))),IP)))
put('31-definition-regular-hint','accepted','regular高度只控制展开次序，不改变类型等价。',lambda b:(b.definition('PropAlias',T,S(),hints={'regular':4294967295}),b.theorem('use',P('p',C('PropAlias'),P('h',V('p'),V('p'))),IP)))
put('32-theorem-nonprop','invalid','与合法def/opaque同形的非Prop theorem必须拒绝。',lambda b:b.theorem('notProp',T,S()))
put('33-loose-variable-type','invalid','声明类型不能有游离绑定变量。',lambda b:b.definition('open',B(0),IP))
put('34-loose-variable-value','invalid','声明值不能有游离绑定变量。',lambda b:b.definition('open',I,B(0)))
put('35-unused-let-unknown-constant','invalid','未使用的let值含未知常量仍需拒绝，不能先ζ消去。',lambda b:b.theorem('use',I,E('x',I,C('missing'),IP)))
put('36-discarded-argument-unknown-constant','invalid','β消去会丢弃的实参含未知常量也应先查。',lambda b:b.theorem('use',I,A(L('x',I,IP),C('missing'))))
put('37-bad-definition-not-trusted','invalid','前一声明本身失败，后续引用不能冒充有效见证。',lambda b:(b.definition('bad',I,S()),b.theorem('use',I,C('bad'))))
def proof_irrel(b):
 b.theorem('h1');b.theorem('h2');bs=[('F',P('h',I,S())),('x',A(V('F'),C('h1')))];b.theorem('use',fold(P,bs,A(V('F'),C('h2'))),fold(L,bs,V('x')))
put('38-theorem-proof-irrelevance','accepted','两已核验同命题证明在依赖命题族中定义等价。',proof_irrel)
put('39-prefix-declaration-independent','accepted','声明名可以同时作为另一声明名前缀，不能混淆名称与声明。',lambda b:(b.definition('tree'),b.definition(('tree','leaf')),b.theorem('use',I,C(('tree','leaf')))))
put('40-used-constant-extra-universe','invalid','无层参声明被实用时多给一个宇宙实参，应拒绝。',lambda b:(b.definition('id'),b.theorem('use',I,C('id',(Z,)))))
put('41-unused-constant-extra-universe','accepted','未用常量宇宙参数数量不提前当作正在用的声明核验。',lambda b:(b.definition('id'),b.expr(C('id',(Z,))),b.theorem('use')))
put('42-unsafe-definition','unsupported','unsafe定义不在支持安全片段中。',lambda b:b.definition('unsafe',safety='unsafe'),{'rust':[2],'lean':[2]})
put('43-partial-definition','unsupported','partial定义不能当作安全总定义。',lambda b:b.definition('partial',safety='partial'),{'rust':[2],'lean':[2]})
put('44-unsafe-opaque','unsupported','unsafe opaque不能当作已核安全见证。',lambda b:b.opaque('unsafe',isUnsafe=True),{'rust':[2],'lean':[2]})
(R/'expected-before-run.json').write_text(json.dumps({'schema':1,'scope':'no-parameter constants, definitions, opaques, theorem references and sequential environments','expectations_written_before_original_execution':True,'note':'Two original checkers are independent witnesses; unsupported and input errors are separate from invalid mathematical declarations. No original output is used to implement DAO rules.','cases':cases},ensure_ascii=False,indent=2)+'\n')
print(len(cases))
