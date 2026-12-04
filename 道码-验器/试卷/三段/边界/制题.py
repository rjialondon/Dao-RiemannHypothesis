from pathlib import Path
from copy import deepcopy
import json,hashlib
R=Path(__file__).resolve().parent;F=R/'fixtures';F.mkdir(exist_ok=True)
PROJECT=R.parents[3]
identity=[json.loads(x) for x in (PROJECT/'验器-原/baseline/fixtures/identity-good.jsonl').read_text().splitlines()]
base=deepcopy(identity[:-1])+[{'il':1,'succ':0},{'ie':7,'sort':1}]
def decl(kind='def',name=1,ty=7,value=0,**kw):
 d={'name':name,'levelParams':[],'type':ty,'value':value}
 if kind=='def':d.update(hints='abbrev',safety='safe')
 if kind=='opaque':d.update(isUnsafe=False)
 d.update(kw);return {kind:d}
def name(i,text,pre=0):return {'in':i,'str':{'pre':pre,'str':text}}
def const(name=1,us=None,ie=8):return {'ie':ie,'const':{'name':name,'us':[] if us is None else us}}
cases=[]
def save(n,extra,want,checked=None,why=''):
 rows=deepcopy(base)+deepcopy(extra)
 p=F/(n+'.jsonl');p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows))
 cases.append({'name':n,'fixture':'试卷/三段/边界/fixtures/'+p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'expected':want,'checked':checked,'purpose':why})
save('input3-01-const-no-us',[{'ie':8,'const':{'name':1}},decl()],'input-error',0,'Const requires explicit us array')
save('input3-02-const-name-bool',[const(True),decl()],'input-error',0,'bool is not a name ID')
save('input3-03-const-us-not-array',[const(us=False),decl()],'input-error',0,'us must be array')
save('input3-04-const-us-bool-item',[const(us=[False]),decl()],'input-error',0,'us elements are level IDs, not booleans')
save('input3-05-const-us-missing-level',[const(us=[2]),decl()],'input-error',0,'even unused constant levels must exist')
save('input3-06-used-nonzero-arity',[decl(),name(4,'copy'),const(us=[0]),decl(name=4,value=8)],'invalid',1,'used zero-parameter declaration cannot take one universe argument')
save('input3-07-unused-nonzero-arity',[const(us=[0]),decl()],'accepted',1,'unused expression does not resolve declaration or enforce arity')
d=decl();del d['def']['hints'];save('input3-08-definition-no-hints',[d],'input-error',0,'definition hints required')
save('input3-09-hint-u32-max',[decl(hints={'regular':4294967295})],'accepted',1,'full uint32 upper endpoint is accepted')
save('input3-10-hint-u32-overflow',[decl(hints={'regular':4294967296})],'input-error',0,'uint32 overflow rejected')
save('input3-11-hint-negative',[decl(hints={'regular':-1})],'input-error',0,'negative height malformed')
save('input3-12-hint-fraction',[decl(hints={'regular':1.5})],'input-error',0,'fraction height malformed')
save('input3-13-hint-extra-key',[decl(hints={'regular':1,'opaque':True})],'input-error',0,'exact hint key set')
save('input3-14-hint-unknown-string',[decl(hints='always')],'input-error',0,'unknown hint malformed')
save('input3-15-safety-unknown',[decl(safety='SAFE')],'input-error',0,'unknown safety malformed')
save('input3-16-opaque-unsafe-integer',[decl('opaque',isUnsafe=0)],'input-error',0,'isUnsafe must be JSON bool')
save('input3-17-opaque-unsafe-true',[decl('opaque',isUnsafe=True)],'unsupported',0,'unsafe opaque explicitly unsupported')
save('input3-18-def-unsafe',[decl(safety='unsafe')],'unsupported',0,'unsafe definition explicitly unsupported')
save('input3-19-mixed-ie-def',[dict(ie=8,**decl())],'input-error',0,'expression and declaration families cannot mix')
save('input3-20-missing-ie-const',[{'const':{'name':1,'us':[]}},decl()],'input-error',0,'known payload requires its family ID')
save('input3-21-mixed-in-def',[dict(in_=4)],'input-error',0,'placeholder')
# Python keyword in cannot be passed directly; replace generated case before freezing manifest.
p=F/'input3-21-mixed-in-def.jsonl'; rows=deepcopy(base)+[{'in':4,**decl()}];p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows));cases[-1]['sha256']=hashlib.sha256(p.read_bytes()).hexdigest();cases[-1]['purpose']='name and declaration families cannot mix'
save('input3-22-opaque-extra-hints',[decl('opaque',hints='abbrev')],'input-error',0,'opaque cannot carry def fields')
save('input3-23-name-alias-duplicate',[decl(),name(4,'identity'),decl(name=4)],'input-error',0,'different name IDs with equal full name cannot bypass duplicate declaration rejection')
save('input3-24-name-quote-path-distinct',[name(4,'x","y'),name(5,'x'),name(6,'y',5),decl(name=4),decl(name=6)],'accepted',2,'single escaped component differs from two path components')
save('input3-25-name-control-slash-distinct',[name(4,'x\n'),name(5,'x\\n'),decl(name=4),decl(name=5)],'accepted',2,'literal newline and backslash-n are distinct names')
save('input3-26-mixed-declaration-batch',[name(4,'O'),name(5,'T'),decl(),decl('opaque',name=4),decl('thm',name=5,ty=4,value=6)],'accepted',3,'def/opaque/thm consecutive schemas and environment values do not leak fields')
unknown=[name(4,'unknown'),const(name=4)]
save('input3-27-unknown-discarded-app',unknown+[{'ie':9,'lam':{'name':2,'type':0,'body':0,'binderInfo':'default'}},{'ie':10,'app':{'fn':9,'arg':8}},decl(value=10)],'invalid',0,'discarded application argument must still infer')
save('input3-28-unknown-unused-let',unknown+[{'ie':9,'letE':{'name':2,'type':0,'value':8,'body':0,'nondep':True}},decl(value=9)],'invalid',0,'nondep/unused Let value is not exempt from checking')
save('input3-29-invalid-unused-declaration',[name(4,'later'),decl(ty=0,value=0),decl('thm',name=4,ty=4,value=6)],'invalid',0,'unused bad earlier declaration rejects before later theorem')
save('input3-30-def-opaque-hint-type-alias',[decl(hints='opaque'),name(4,'later'),const(),{'ie':9,'lam':{'name':2,'type':8,'body':5,'binderInfo':'default'}},decl('thm',name=4,ty=4,value=9)],'accepted',2,'def hint opaque remains transparent for conversion under lambda')
save('input3-31-long-name-control-distinct',[name(4,'甲'*1024+'\n'),name(5,'甲'*1024+'\\n'),decl(name=4),decl(name=5)],'accepted',2,'long UTF-8 name keys retain control-character versus literal escape distinction')
(R/'清单.json').write_text(json.dumps({'scope':'Independent parser, boundary, name-key, batch, and discarded-term checks; expectations declared before execution','cases':cases},ensure_ascii=False,indent=2)+'\n')
# Separate same-process reentry checks get a clean predecessor environment.
first=deepcopy(base)+[decl()]
second=deepcopy(base)+[name(4,'copy'),const(),decl(name=4,value=8)]
for n,rows in [('reentry-first',first),('reentry-second',second)]:
 (F/(n+'.jsonl')).write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows))
(R/'重入.dao').write_text('''震 卷首 展
家人 "导出" "../../../源码/表示/导出.dao"
离 "核导出" 导出 "核导出"
召 "甲文" 【艮为山卦】 开卷展读 "fixtures/reentry-first.jsonl"
召 "乙文" 【艮为山卦】 开卷展读 "fixtures/reentry-second.jsonl"
召 核导出 甲文 = "甲"
召 核导出 乙文 = "乙"
召 "甲码" 【巽为风卦】 项 甲 0
召 "乙码" 【巽为风卦】 项 乙 0
兑 甲码
兑 乙码
艮 卷终
''')
(R/'重入预期.json').write_text(json.dumps({'codes':[0,1],'reason':'Second call must not retain definition from first call; each export starts a fresh verified environment.'},indent=2)+'\n')
print(len(cases))
