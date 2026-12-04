import argparse,hashlib,json,subprocess,time
from pathlib import Path

if not __debug__:
    raise SystemExit("本工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。")
ap=argparse.ArgumentParser(description='Run the two pinned checkers on the local positive/negative witness pair.')
ap.add_argument('--work',required=True,type=Path)
ap.add_argument('--lock',required=True,type=Path)
ap.add_argument('--nanoda',required=True,type=Path)
ap.add_argument('--con-leche',required=True,type=Path)
args=ap.parse_args()
H=args.work.resolve()
lock=json.loads(args.lock.read_text())
bins={'lean':args.con_leche.resolve(),'rust':args.nanoda.resolve()}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=[]
for kind,binary in bins.items():
 bh=sha(binary);assert bh==lock[kind]['binary_sha256_observed_macos_arm64']
 for label,inputname in [('positive','actual-daocode.ndjson'),('negative','bad-proof.ndjson')]:
  cmd=[str(binary),'--verified','--jobs=1',str(H/inputname)] if kind=='lean' else [str(binary),str(H/(label+'-nanoda-config.json'))]
  if kind=='rust':
   cfg=json.loads((H/(label+'-nanoda-config.json')).read_text())
   assert cfg['permitted_axioms']==['propext'] and cfg['unpermitted_axiom_hard_error'] and not cfg['unsafe_permit_all_axioms']
  t=time.monotonic();p=subprocess.run(cmd,cwd=H,capture_output=True,timeout=30)
  prefix=H/(kind+'-'+label)
  Path(str(prefix)+'.stdout.txt').write_bytes(p.stdout);Path(str(prefix)+'.stderr.txt').write_bytes(p.stderr)
  v={'kind':kind,'case':label,'argv':cmd,'binary_sha256':bh,'binary_matches_lock':True,'checker_source_commit':lock[kind]['commit'],'lock_path':str(args.lock),'lock_sha256':sha(args.lock),'input_sha256':sha(H/inputname),'elapsed_seconds':time.monotonic()-t,'returncode':p.returncode,'stdout_sha256':hashlib.sha256(p.stdout).hexdigest(),'stderr_sha256':hashlib.sha256(p.stderr).hexdigest()}
  target='New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1'
  if label=='positive':
   ok=p.returncode==0 and ((b'accepted 19 declarations (--verified)' in p.stdout) if kind=='lean' else (b'Checked 33 declarations with no errors' in p.stdout and target.encode() in p.stdout))
  else:
   ok=(p.returncode==1 and ('type mismatch in theorem '+target).encode() in p.stderr) if kind=='lean' else (p.returncode==101 and b'self.def_eq(u, v)' in p.stderr)
  v['expected_verdict_observed']=ok
  Path(str(prefix)+'.json').write_text(json.dumps(v,indent=2)+'\n');results.append(v)
  print(kind,label,'exit',p.returncode,'seconds',round(v['elapsed_seconds'],3));print(p.stdout.decode());print(p.stderr.decode())
(H/'kernel-results.json').write_text(json.dumps(results,indent=2)+'\n')
assert all(r['expected_verdict_observed'] for r in results)
