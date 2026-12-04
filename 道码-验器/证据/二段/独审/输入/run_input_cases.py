from pathlib import Path
import copy,json,subprocess,time,hashlib
R=Path(__file__).resolve().parent.parent;A=R/'input2-audit'
BASE=[json.loads(x) for x in (R/'baseline/fixtures/identity-good.jsonl').read_text().splitlines()]
CASES=[]
def add(n,items,code=4,position=None):
 b=copy.deepcopy(BASE); pos=len(b)-1 if position is None else position
 b[pos:pos]=items;CASES.append((n,b,code))
add('identity-unchanged',[],0)
for value,tag in [(True,'bool'),(-1,'negative'),(1.0,'float'),('1','string')]:add('il-'+tag,[{'il':value,'succ':0}])
add('il-zero-redefinition',[{'il':0,'succ':0}])
add('il-duplicate',[{'il':1,'succ':0},{'il':1,'max':[0,0]}])
add('il-self',[{'il':1,'succ':1}])
add('il-forward',[{'il':1,'succ':2},{'il':2,'succ':0}])
add('il-missing',[{'il':1}])
add('il-extra',[{'il':1,'succ':0,'extra':0}])
add('il-ambiguous',[{'il':1,'succ':0,'max':[0,0]}])
add('il-4096',[{'il':4096,'succ':0}],0)
add('il-4097',[{'il':4097,'succ':0}],3)
add('il-six-digit',[{'il':100000,'succ':0}],3)
for op in ['succ','max','imax']:
 if op=='succ':variants=[([], 'array'),({},'object'),(True,'bool'),(-1,'negative'),(0.0,'float'),('0','string')]
 else:variants=[({},'object'),(0,'number'),([0],'short'),([0,0,0],'long'),([0,False],'bool-item'),([0,-1],'negative-item'),([0,0.0],'float-item'),([0,'0'],'string-item'),([0,99],'missing-right'),([99,0],'missing-left')]
 for val,tag in variants:add(op+'-'+tag,[{'il':1,op:val}])
add('level-param-unimplemented',[{'il':1,'param':2}],2)
add('levels-256',[{'il':i,'max':[0,0]} for i in range(1,257)],0)
add('levels-257',[{'il':i,'max':[0,0]} for i in range(1,258)],3)
add('level-value-32',[{'il':i,'succ':i-1} for i in range(1,33)],0)
add('level-value-33',[{'il':i,'succ':i-1} for i in range(1,34)],3)
for value,tag in [(True,'bool'),(-1,'negative'),(0.0,'float'),('0','string'),(99,'missing')]:add('sort-'+tag,[{'ie':7,'sort':value}])
add('sort-level-32',[*({'il':i,'succ':i-1} for i in range(1,33)),{'ie':7,'sort':32}],0)
add('app-valid-unused',[{'ie':7,'app':{'fn':6,'arg':0}}],0)
for part,tag in [({'fn':6},'missing-arg'),({'arg':0},'missing-fn'),({'fn':6,'arg':0,'junk':1},'extra'),({'fn':True,'arg':0},'bool-fn'),({'fn':6,'arg':0.0},'float-arg'),({'fn':8,'arg':0},'forward-fn'),({'fn':6,'arg':8},'forward-arg'),({'fn':7,'arg':0},'self-fn'),({'fn':6,'arg':7},'self-arg')]:add('app-'+tag,[{'ie':7,'app':part}])
add('app-duplicate-ie',[{'ie':0,'app':{'fn':6,'arg':0}}])
LET={'name':3,'type':0,'value':0,'body':1,'nondep':False}
for flag in [False,True]:add('let-valid-unused-'+str(flag).lower(),[{'ie':7,'letE':dict(LET,nondep=flag)}],0)
for field in LET:
 part=dict(LET);part.pop(field);add('let-missing-'+field,[{'ie':7,'letE':part}])
for val,tag in [(0,'zero'),(1,'one'),('false','string'),(None,'null'),([], 'array')]:add('let-nondep-'+tag,[{'ie':7,'letE':dict(LET,nondep=val)}])
add('let-extra',[{'ie':7,'letE':dict(LET,junk=1)}])
for field in ['name','type','value','body']:
 add('let-bool-'+field,[{'ie':7,'letE':dict(LET,**{field:True})}])
 add('let-missingref-'+field,[{'ie':7,'letE':dict(LET,**{field:99})}])
 if field!='name':add('let-self-'+field,[{'ie':7,'letE':dict(LET,**{field:7})}])
add('app-expansion-overflow',[{'ie':7+i,'app':{'fn':(0 if i==0 else 6+i),'arg':(0 if i==0 else 6+i)}} for i in range(12)],3)
add('app-depth-32-unused',[{'ie':7+i,'app':{'fn':(0 if i==0 else 6+i),'arg':0}} for i in range(31)],0)
add('app-depth-33',[{'ie':7+i,'app':{'fn':(0 if i==0 else 6+i),'arg':0}} for i in range(32)],3)
add('let-expansion-overflow',[{'ie':7+i,'letE':dict(LET,type=(0 if i==0 else 6+i),value=(0 if i==0 else 6+i),body=(0 if i==0 else 6+i))} for i in range(8)],3)
exe=R/'道码版/香炉成品/解/香炉-macos-arm64/香炉';entry=A/'frozen-initial/源码/核验导出.dao'
(A/'cases').mkdir(exist_ok=True);(A/'logs').mkdir(exist_ok=True)
rows=[]
for index,(name,lines,expect) in enumerate(CASES,1):
 p=A/'cases'/(name+'.jsonl');p.write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in lines))
 t=time.monotonic();run=subprocess.run([str(exe),str(entry),str(p)],capture_output=True,timeout=15)
 (A/'logs'/(name+'.stdout')).write_bytes(run.stdout);(A/'logs'/(name+'.stderr')).write_bytes(run.stderr)
 try:actual=json.loads(run.stdout)
 except Exception as e:actual={'error':str(e)}
 row={'name':name,'expected':expect,'result':actual,'process_exit':run.returncode,'stderr_empty':not run.stderr,'seconds':time.monotonic()-t,'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'stdout_sha256':hashlib.sha256(run.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(run.stderr).hexdigest(),'match':run.returncode==0 and not run.stderr and actual.get('code')==expect}
 rows.append(row)
 if not row['match'] or index%10==0:print(index,len(CASES),name,row['match'],actual,flush=True)
(A/'initial-field-results.json').write_text(json.dumps({'sources':json.loads((A/'initial-source-sha256.json').read_text()),'engine_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'cases':rows},ensure_ascii=False,indent=2)+'\n')
print('DONE',len(rows),'mismatches',[(x['name'],x['result']) for x in rows if not x['match']],flush=True)
