#!/usr/bin/env python3
"""同一进程连续核两份输入，只比较预定输出；不承接证明规则。"""
from pathlib import Path
import argparse,hashlib,json,subprocess,tempfile,time
R=Path(__file__).resolve().parent;P=R.parents[2]
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('--compiled',type=Path,help='本地同源编译的重入小尺')
a.add_argument('--output',type=Path)
a=a.parse_args()
out=a.output.resolve() if a.output else Path(tempfile.mkdtemp(prefix='dao-riemann-reentry-'))
if a.output:out.mkdir(parents=True,exist_ok=False)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sources():return {str(p.relative_to(P)):sha(p) for p in sorted((P/'源码').rglob('*.dao'))}
if a.compiled:
 engine=a.compiled.resolve(strict=True);cmd=[str(engine)]
else:
 got=subprocess.run(['sh',str(P/'香炉成品/取用.sh')],capture_output=True,text=True,check=True)
 engine=Path(got.stdout.strip());cmd=[str(engine),str(R/'重入.dao')]
before=sources();t=time.monotonic()
p=subprocess.run(cmd,cwd=R,capture_output=True,timeout=30)
after=sources();(out/'stdout').write_bytes(p.stdout);(out/'stderr').write_bytes(p.stderr)
receipt={'sources':before,'sources_after':after,'sources_unchanged':before==after,'engine_sha256':sha(engine),'entry_sha256':sha(R/'重入.dao'),'fixtures':{n:sha(R/'fixtures'/n) for n in ['reentry-first.jsonl','reentry-second.jsonl']},'expected_codes':[0,1],'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest(),'seconds':time.monotonic()-t,'exit_code':p.returncode,'passed':p.returncode==0 and p.stdout==b'0\n1\n' and not p.stderr and before==after,'binding':'compiled entry requires separate compilation receipt' if a.compiled else 'interpreted entry plus source hashes'}
(out/'回单.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'passed':receipt['passed'],'output':str(out)},ensure_ascii=False))
raise SystemExit(0 if receipt['passed'] else 1)
