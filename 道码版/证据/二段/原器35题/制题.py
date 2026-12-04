#!/usr/bin/env python3
"""Only constructs independent hand-authored export fixtures. No proof checker."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parent
Z=('zero',)
def U(x):return ('succ',x)
def M(a,b):return ('max',a,b)
def IM(a,b):return ('imax',a,b)
def S(u=Z):return ('sort',u)
def V(n):return ('var',n)
def B(i):return ('raw-bvar',i)
def P(n,t,b):return ('forallE',n,t,b)
def L(n,t,b):return ('lam',n,t,b)
def A(f,x):return ('app',f,x)
def E(n,t,v,b,nondep=False):return ('letE',n,t,v,b,nondep)
def fold(kind,binders,body):
 for n,t in reversed(binders):body=kind(n,t,body)
 return body

def forall(bs,b):return fold(P,bs,b)
def lambdas(bs,b):return fold(L,bs,b)
I=P('p',S(),P('h',V('p'),V('p')))
IP=L('p',S(),L('h',V('p'),V('h')))
base=[('p',S()),('h',V('p'))]
mix=[('p',S()),('q',S()),('h',V('p')),('k',V('q'))]
D=lambda level:[('A',S(level)),('P',P('a',V('A'),S())),('x',V('A')),('h',A(V('P'),V('x')))]
class Builder:
 def __init__(self):
  self.rows=[{'meta':{'exporter':{'name':'independent-app-let-fixtures','version':'1.0.0'},'format':{'version':'3.1.0'},'lean':{'version':'not-generated-by-Lean','githash':'not-applicable'}}}]
  self.ns={};self.ls={Z:0};self.es={}
 def name(self,n):
  if n not in self.ns:
   i=len(self.ns)+1;self.ns[n]=i;self.rows.append({'in':i,'str':{'pre':0,'str':n}})
  return self.ns[n]
 def level(self,l):
  if l in self.ls:return self.ls[l]
  typ=l[0]
  value=self.level(l[1]) if typ=='succ' else [self.level(l[1]),self.level(l[2])]
  i=len(self.ls);self.ls[l]=i;self.rows.append({'il':i,typ:value});return i
 def expr(self,n,env=()):
  t=n[0]
  if t=='sort':t='sort';p=self.level(n[1])
  elif t=='var':t='bvar';p=env[::-1].index(n[1])
  elif t=='raw-bvar':t='bvar';p=n[1]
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
 def theorem(self,n,ty,proof):
  name=self.name(n);typ=self.expr(ty);value=self.expr(proof);self.rows.append({'thm':{'name':name,'levelParams':[],'type':typ,'value':value}})

cases=[]
def put(name,ty,proof,status,purpose,extra=None,feature=None,mutate=None):
 b=Builder();b.theorem(name,ty,proof)
 if extra:b.theorem(name+'_second',extra[0],extra[1])
 if mutate:mutate(b.rows)
 data=''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in b.rows).encode();p=R/'fixtures'/(name+'.jsonl');p.parent.mkdir(exist_ok=True);p.write_bytes(data)
 cases.append(dict(name=name,fixture='fixtures/'+p.name,sha256=hashlib.sha256(data).hexdigest(),expected=status,expected_checked=(2 if extra else 1) if status=='accepted' else None,purpose=purpose,feature=feature or 'app-let-concrete-level',expected_original_exit={'rust':0 if status=='accepted' else 101,'lean':0 if status=='accepted' else 1},classification='semantic-positive' if status=='accepted' else 'semantic-negative'))
put('01-app-local-identity',I,lambdas(base,A(L('x',V('p'),V('x')),V('h'))),'accepted','应用局部恒等函数到证明h。')
put('02-app-whole-identity',I,A(L('F',I,V('F')),IP),'accepted','闭合恒等证明作为参数传入再返回。')
put('03-app-two-arguments',I,lambdas(base,A(A(IP,V('p')),V('h'))),'accepted','依次应用多态恒等证明的p和h。')
put('04-app-not-function',I,lambdas(base,A(V('h'),V('h'))),'invalid','证明h的型是p，不是Pi，不能作函数。')
bs=[('p',S()),('q',S()),('h',V('p'))]
put('05-app-wrong-argument',forall(bs,V('p')),lambdas(bs,A(L('x',V('q'),V('x')),V('h'))),'invalid','函数要求q的证明而实参是p的证明。')
body=A(A(L('x',V('p'),L('y',V('q'),V('x'))),V('h')),V('k'))
put('06-beta-avoid-capture',forall(mix,V('p')),lambdas(mix,body),'accepted','替换h进入lambda y时必须移位，返回外层p的证明。')
body=A(A(L('x',V('p'),L('y',V('q'),V('y'))),V('h')),V('k'))
put('07-beta-wrong-return',forall(mix,V('p')),lambdas(mix,body),'invalid','返回内层q的证明却声明p；不可靠捕获误接受。')
bs=D(U(Z));b=A(A(L('a',V('A'),L('z',A(V('P'),V('a')),V('z'))),V('x')),V('h'))
put('08-dependent-application',forall(bs,A(V('P'),V('x'))),lambdas(bs,b),'accepted','Pi余域依赖实参x；实例化后需要P x。')
bs=[('A',S(U(Z))),('P',P('a',V('A'),S())),('x',V('A')),('y',V('A')),('hy',A(V('P'),V('y')))]
b=A(A(L('a',V('A'),L('z',A(V('P'),V('a')),V('z'))),V('x')),V('hy'))
put('09-dependent-wrong-argument',forall(bs,A(V('P'),V('x'))),lambdas(bs,b),'invalid','P y不等于P x，不能给期望P x的函数。')
bs=[('p',S()),('f',A(L('Q',S(),V('Q')),P('x',V('p'),V('p')))),('h',V('p'))]
put('10-function-type-beta',forall(bs,V('p')),lambdas(bs,A(V('f'),V('h'))),'accepted','函数型头部要beta归约后才能看见Pi。')
put('11-theorem-type-beta',A(L('Q',S(),V('Q')),I),IP,'accepted','声明型本身是一个beta红式。')
put('12-theorem-type-nested-beta',A(A(L('Q',S(),L('R',S(),V('Q'))),I),I),IP,'accepted','声明型两层beta归约后为恒等命题。')
put('13-bad-beta-type-argument',A(L('Q',S(),V('Q')),S()),IP,'invalid','声明型中的函数要求Prop项，传入Prop本身（Sort1）。')
put('14-let-proof',I,lambdas(base,E('x',V('p'),V('h'),V('x'))),'accepted','let绑定证明再返回。')
bs=[('p',S()),('q',S()),('h',V('p'))]
put('15-let-unused-bad-value',forall(bs,V('p')),lambdas(bs,E('x',V('q'),V('h'),V('h'))),'invalid','即使let变量未使用，也须查值是否属于所声明型。')
put('16-let-annotation-not-type',I,lambdas(base,E('x',L('u',V('p'),V('u')),V('h'),V('h'))),'invalid','let类型注解给了lambda项，不是类型。')
put('17-let-unused-unbound-value',I,lambdas(base,E('x',V('p'),B(999),V('h'))),'invalid','未使用的let值仍有未绑定变量，不可直接zeta跳过检查。')
put('18-let-type-alias',I,lambdas(base,E('q',S(),V('p'),E('x',V('q'),V('h'),V('x')))),'accepted','let将命题p别名为q，内层注解q与h的p应定义等价。')
put('19-theorem-type-let',E('Q',S(),I,V('Q')),IP,'accepted','声明型由let展开得到恒等命题。')
put('20-let-function-application',I,lambdas(base,E('f',P('x',V('p'),V('p')),L('x',V('p'),V('x')),A(V('f'),V('h')))),'accepted','let函数值展开后接应用。')
put('21-let-avoid-capture',forall(mix,V('p')),lambdas(mix,E('x',V('p'),V('h'),A(L('y',V('q'),V('x')),V('k')))),'accepted','let替换在lambda之下保护外部h不被y捕获。')
put('22-let-nondep-true-unused',I,lambdas(base,E('x',V('p'),V('h'),V('h'),True)),'accepted','nondep=true且body实际未用let变量。')
put('23-let-nested-alias-function',I,lambdas(base,E('q',S(),V('p'),E('f',P('z',V('q'),V('q')),L('z',V('q'),V('z')),A(V('f'),V('h'))))),'accepted','嵌套let别名与函数应用协作，不能只替换最外一层。')
bs=D(M(U(Z),Z));bp=D(U(Z));put('24-level-max-equality',forall(bs,A(V('P'),V('x'))),lambdas(bp,V('h')),'accepted','A域的max(1,0)与1相同，符号结构不同但层等价。')
put('25-level-imax-zero',P('p',S(IM(U(Z),Z)),P('h',V('p'),V('p'))),IP,'accepted','imax(1,0)=0，Prop域正确。')
bs=D(IM(U(U(Z)),U(Z)));bp=D(U(U(Z)));put('26-level-imax-positive',forall(bs,A(V('P'),V('x'))),lambdas(bp,V('h')),'accepted','imax(2,1)=2，保持具体正层的最大值规则。')
bs=D(U(Z));bp=D(U(U(Z)));put('27-level-mismatch',forall(bs,A(V('P'),V('x'))),lambdas(bp,V('h')),'invalid','A域Sort1与Sort2不等，不能默认为宇宙累积接受。')
put('28-level-imax-wrong-domain',P('p',S(IM(U(Z),Z)),P('h',V('p'),V('p'))),L('p',S(U(Z)),L('h',V('p'),V('h'))),'invalid','声明Prop域，证明却使用Type域；层化简后仍须检查不同。')
put('29-second-declaration-bad',I,lambdas(base,A(L('x',V('p'),V('x')),V('h'))),'invalid','第一声明正确，第二声明的应用非法，整文件不得接受。',extra=(I,lambdas(base,A(V('h'),V('h')))))
put('30-two-declarations-good',I,lambdas(base,A(L('x',V('p'),V('x')),V('h'))),'accepted','一条beta、一条let声明均需核验。',extra=(I,lambdas(base,E('x',V('p'),V('h'),V('x')))))
bs=[('p',S()),('P',P('h',V('p'),S())),('h1',V('p')),('h2',V('p')),('hp',A(V('P'),V('h1')))]
put('31-proof-irrelevance',forall(bs,A(V('P'),V('h2'))),lambdas(bs,V('hp')),'accepted','h1/h2是同命题证明，P h1与P h2因证明无关性定义等价。',feature='proof-irrelevance')
bs=[('A',S(U(Z))),('F',P('f',P('x',V('A'),V('A')),S())),('f',P('x',V('A'),V('A'))),('h',A(V('F'),V('f')))]
put('32-function-eta',forall(bs,A(V('F'),L('x',V('A'),A(V('f'),V('x'))))),lambdas(bs,V('h')),'accepted','F f与F(lambda x => f x)需函数eta定义等价。',feature='function-eta')
# Explicit unsupported-format boundaries are separate from mathematical invalidity.
b=Builder();b.theorem('forward-ref',I,lambdas(base,A(L('x',V('p'),V('x')),V('h'))))
for row in b.rows:
 if 'app' in row:row['app']['arg']=999;break
data=''.join(json.dumps(x,separators=(',',':'))+'\n' for x in b.rows).encode();p=R/'fixtures/33-app-forward-reference.jsonl';p.write_bytes(data)
cases.append(dict(name='33-app-forward-reference',fixture='fixtures/'+p.name,sha256=hashlib.sha256(data).hexdigest(),expected='input-error',expected_checked=None,purpose='前向/缺号引用是输入结构错误，不是数学反例。',feature='input-reference',expected_original_exit=None,classification='input-negative'))
b=Builder();b.theorem('let-forward-ref',I,lambdas(base,E('x',V('p'),V('h'),V('x'))))
for row in b.rows:
 if 'letE' in row:row['letE']['value']=999;break
data=''.join(json.dumps(x,separators=(',',':'))+'\n' for x in b.rows).encode();p=R/'fixtures/34-let-forward-reference.jsonl';p.write_bytes(data)
cases.append(dict(name='34-let-forward-reference',fixture='fixtures/'+p.name,sha256=hashlib.sha256(data).hexdigest(),expected='input-error',expected_checked=None,purpose='let值缺号引用不得填默认值或跳过。',feature='input-reference',expected_original_exit=None,classification='input-negative'))
(R/'expected.json').write_text(json.dumps(dict(schema=1,scope='App/Let/concrete Level zero-succ-max-imax, no Const/inductive/level params',expectations_written_before_original_execution=True,note='input-error entries are format/reference negatives; original nonzero status is not mathematical evidence. Proof-irrelevance/eta may be beyond current DAO implementation, but original accepted result must never be relabelled invalid.',cases=cases),ensure_ascii=False,indent=2)+'\n')
print(len(cases))
