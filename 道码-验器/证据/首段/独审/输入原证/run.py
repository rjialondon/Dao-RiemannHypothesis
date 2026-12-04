from pathlib import Path
import json,hashlib,subprocess,time,copy
root=Path('<scratch>'); out=root/'scratch/audit-input'
engine=root/'道码版/香炉成品/解/香炉-macos-arm64/香炉'; runner=root/'道码版/源码/核验导出.dao'; jrunner=out/'json-probe.dao'
rows=[]
def run(name,data,expected,kind='json'):
 p=out/(name+('.jsonl' if kind=='export' else '.json'));p.write_bytes(data if isinstance(data,bytes) else data.encode())
 cmd=[str(engine),str(runner if kind=='export' else jrunner),str(p)]
 start=time.monotonic()
 try:
  r=subprocess.run(cmd,cwd=root,capture_output=True,timeout=20); text=r.stdout.decode('utf-8','replace');obj=json.loads(text);actual=obj['code'] if kind=='export' else obj[0]
  row={'name':name,'kind':kind,'expected_code':expected,'actual_code':actual,'match':actual==expected,'process_exit':r.returncode,'stdout':text,'stderr':r.stderr.decode('utf-8','replace'),'seconds':time.monotonic()-start,'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 except Exception as e: row={'name':name,'kind':kind,'expected_code':expected,'error':repr(e),'seconds':time.monotonic()-start,'match':False}
 rows.append(row);(out/'results.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
 if not row['match']:print(json.dumps(row,ensure_ascii=False),flush=True)
for name,text,code in [
 ('empty','',4),('spaces','  \n\t\r ',4),('true','true',0),('false','false',0),('null','null',0),('false-suffix','falsee',4),('null-prefix','nul',4),('wrong-case','True',4),
 ('number-negative-zero','-0',0),('number-precise','12345678901234567890123456789012345678901234567890',0),('number-exponent','-123.45e+67',0),('number-no-exp','1e',4),('number-no-decimal','1.',4),('number-leading-zero','01',4),('number-plus','+1',4),('number-double-minus','--1',4),
 ('object-empty','{}',0),('array-empty','[]',0),('nested','{"x":[null,true,false,1,"字"]}',0),('missing-colon','{"a" 1}',4),('missing-comma','[1 2]',4),('trailing-comma','[1,]',4),('object-trailing-comma','{"a":1,}',4),('duplicate','{"x":1,"x":2}',4),('escaped-duplicate','{"x":1,"\\u0078":2}',4),('tail','{} {}',4),
 ('escape-scalar','"\\u4e2d\\u6587"',0),('escape-surrogate','"\\uD83D\\uDE00"',0),('escape-null','"\\u0000"',2),('surrogate-high-only','"\\ud800"',4),('surrogate-low-only','"\\udc00"',4),('surrogate-high-bad-low','"\\ud800\\u0001"',4),('unknown-escape','"\\x20"',4),('unescaped-control','"a\nb"',4),('bad-short-unicode','"\\u12"',4),('escapes','"\\b\\f\\n\\r\\t\\/\\\\\\\""',0),
 ('utf8-astral','"𠀀😀中文"',0),('bad-utf8-overlong',b'"\xc0\x80"',4),('bad-utf8-surrogate',b'"\xed\xa0\x80"',4),('bad-utf8-outside',b'"\xf4\x90\x80\x80"',4),('bad-utf8-truncated',b'"\xf0\x9f"',4),('depth32','['*32+'0'+']'*32,0),('depth33','['*33+'0'+']'*33,3),('byte-limit',' '*65537,3)
]:run(name,text,code)
base=[json.loads(x) for x in (root/'baseline/fixtures/identity-good.jsonl').read_text().splitlines()]
def ser(x,trailing=True):return '\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in x)+ ('\n' if trailing else '')
def erun(name,obj,expected,trailing=True):run(name,ser(obj,trailing),expected,'export')
erun('identity-control',base,0)
x=copy.deepcopy(base); x[-1]['thm']['value']=0;erun('wrong-value',x,1)
x=copy.deepcopy(base); x[-1]['thm']['value']=4096;erun('unknown-value',x,4)
x=copy.deepcopy(base); x[-1]['thm']['value']=4097;erun('over-limit-value',x,3)
x=copy.deepcopy(base); x[-1]['thm']['value']=6.0;erun('float-value',x,4)
x=copy.deepcopy(base);x[4]['ie']=7
for o in x:
 for k in ['lam','forallE']:
  if k in o:
   for field in ['type','body']:
    if o[k][field]==0:o[k][field]=7
erun('sparse-expression-id',x,4)
x=copy.deepcopy(base);x[1]['in']=4;x[-1]['thm']['name']=4;erun('sparse-name-id',x,4)
x=copy.deepcopy(base);x.insert(-1,{'ie':7,'sort':0});erun('duplicate-expression-different-id',x,4)
x=copy.deepcopy(base);x.insert(-1,{'in':4,'str':{'pre':0,'str':'identity'}});erun('duplicate-name-different-id',x,4)
x=copy.deepcopy(base);x.extend([{'in':4,'str':{'pre':0,'str':'identity'}},copy.deepcopy(base[-1])]);x[-1]['thm']['name']=4;erun('duplicate-declaration-full-name',x,4)
x=copy.deepcopy(base);x.insert(-1,{'in':4,'str':{'pre':0,'str':'second'}});x.append(copy.deepcopy(x[-1]));x[-1]['thm']['name']=4;erun('two-valid-declarations',x,0)
x=copy.deepcopy(base);x.extend({'in':i+4,'str':{'pre':0,'str':'unused'+str(i)}} for i in range(501));assert len(x)==513;erun('513-nonempty-lines',x,3,False)
print('finished',len(rows),'mismatches',sum(not x['match'] for x in rows),flush=True)
