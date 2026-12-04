from pathlib import Path
import collections,datetime,gzip,hashlib,json,re,subprocess,sys
r=Path(sys.argv[1] if len(sys.argv)>1 else '<project>')
out=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def git(root,*args):return subprocess.check_output(['git',*args],cwd=root)
def files(root):return [p.decode() for p in git(root,'ls-files','-z').split(b'\0') if p]
def scan(name):
 d=r/'上游原版'/name; ns=files(d); rows=[]; groups=collections.defaultdict(lambda:[0,0]);hits=[];packed=[]
 for n in ns:
  p=d/n;b=p.read_bytes();e=p.suffix
  if e in ('.rs','.lean','.c'):
   text=b.decode(); lines=text.splitlines()
   functions=[]
   if e=='.rs':
    for i,line in enumerate(lines,1):
     m=re.match(r'\s*(?:pub(?:\([^)]*\))?\s+)?(?:unsafe\s+)?fn\s+(\w+)',line)
     if m:functions.append(dict(name=m.group(1),line=i))
   rows.append(dict(path=n,sha256=sha(b),bytes=len(b),lines=len(lines),lexical_fn=functions))
   key='/'.join(n.split('/')[:2]) if '/' in n else n
   groups[key][0]+=1; groups[key][1]+=len(lines)
  if e in ('.lean','.rs','.md','.txt','.json','.jsonl','.ndjson'):
   for i,line in enumerate(b.decode(errors='replace').splitlines(),1):
    if re.search('riemann|黎曼',line,re.I): hits.append(dict(path=n,line=i,text=line[:400]))
  if e=='.gz':
   with gzip.open(p,'rb') as f:unpacked=f.read(32*1024*1024+1)
   packed.append(dict(path=n,scanned_bytes=len(unpacked),complete=len(unpacked)<=32*1024*1024,riemann_text_hits=len(re.findall(rb'(?i)riemann',unpacked))))
 return dict(commit=git(d,'rev-parse','HEAD').decode().strip(),clean=not bool(git(d,'status','--porcelain')),tracked_files=len(ns),extension_counts=dict(collections.Counter(Path(n).suffix for n in ns)),source_files=rows,groups=dict(groups),riemann_named_files=[n for n in ns if re.search('riemann|黎曼',n,re.I)],riemann_text_hits=hits,gzip_scans=packed)
result=dict(schema=1,date=datetime.datetime.now(datetime.timezone.utc).isoformat(),project_commit=git(r,'rev-parse','HEAD').decode().strip(),kind='只读静态盘点；非新运行结果、非完成率',upstream={k:scan(k) for k in ('nanoda-rust','con-leche-lean')})
assert result['upstream']['nanoda-rust']['commit']=='7aa17cf6d5aca6a298db935f5a317076db2d1e25'
assert result['upstream']['con-leche-lean']['commit']=='f619b39396be03e2a51ee96aa9ff20f9df6f3b78'
result['dao_sources']=[]
for p in sorted((r/'道码版/源码').rglob('*.dao')):
 b=p.read_bytes();text=b.decode(); fs=[]
 for i,line in enumerate(text.splitlines(),1):
  m=re.match(r'益 "([^"]+)"',line)
  if m:fs.append(dict(name=m.group(1),line=i))
 result['dao_sources'].append(dict(path=str(p.relative_to(r)),sha256=sha(b),lines=len(text.splitlines()),functions=fs))
(out/'全量范围盘点.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
for name,v in result['upstream'].items():
 print(name,v['tracked_files'],len(v['source_files']),sum(x['lines'] for x in v['source_files']))
 print('RH',v['riemann_named_files'],len(v['riemann_text_hits']),'compressed',len(v['gzip_scans']))
print(out/'全量范围盘点.json')
