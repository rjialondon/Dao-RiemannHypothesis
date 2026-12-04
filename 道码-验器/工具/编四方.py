#!/usr/bin/env python3
"""Verify an isolated prebuilt tool copy, then compile DAO; no proof business."""
import argparse, hashlib, json, os, signal, subprocess, tempfile, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--toolchain',type=Path,required=True,help='观根外的已复制套件根，含升/与药包/')
    ap.add_argument('--clang',type=Path,required=True)
    ap.add_argument('--source',type=Path,default=ROOT/'源码/核验导出.dao')
    ap.add_argument('--output',type=Path,required=True,help='新产物路径，不覆盖已有产物')
    ap.add_argument('--timeout-seconds',type=int,default=90,help='单次编译限时，1..600秒；默认90')
    a=ap.parse_args()
    if not 1 <= a.timeout_seconds <= 600:ap.error('timeout-seconds须为1..600')
    tc=a.toolchain.resolve(strict=True);clang=a.clang.resolve(strict=True);source=a.source.resolve(strict=True);out=a.output.resolve()
    m=json.loads((ROOT/'证据/首段/四方器件.json').read_text())
    for item in m['files']+m['generated_files']:
        p=tc/Path(item['dest']).relative_to('toolchain')
        if sha(p)!=item['sha256']:raise RuntimeError('套件指纹不合: '+item['dest'])
    if sha(clang)!=m['clang']['sha256']:raise RuntimeError('clang指纹不合')
    for p in (out,Path(str(out)+'.ll'),Path(str(out)+'.o'),Path(str(out)+'.编译.json')):
        if p.exists():raise RuntimeError('拒绝覆盖: '+str(p))
    out.parent.mkdir(parents=True,exist_ok=True)
    env=dict(os.environ)
    for k in ('SIFANG_ZHI_IR','SIFANG_DING','SIFANG_DAI_YUAN','DAOX','DINGQUAN','DINGDAN'):env.pop(k,None)
    env.update(SIFANG_KU=str(tc/'药包')+'/',SIFANG_SHENG='1',DAOMA_CLANG=str(clang))
    # 本项目业务源码全集加指定入口；不冒称扫描任意外部项目的动态导入。
    known={str(p.relative_to(ROOT)):p for p in (ROOT/'源码').rglob('*.dao')}
    if source not in known.values():known['<entry>']=source
    before={name:sha(p) for name,p in known.items()}
    t=time.monotonic()
    with tempfile.TemporaryDirectory(prefix='dao-riemann-sifang-') as temporary:
        env['TMPDIR']=temporary
        process=subprocess.Popen([str(tc/'升/四方鼎'),str(source),str(out)],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        timed_out=False
        try:stdout,stderr=process.communicate(timeout=a.timeout_seconds)
        except subprocess.TimeoutExpired:
            timed_out=True
            os.killpg(process.pid,signal.SIGKILL)
            stdout,stderr=process.communicate()
        p=subprocess.CompletedProcess(process.args,process.returncode,stdout,stderr)
    after={name:sha(p) for name,p in known.items()}
    unchanged=before==after
    receipt=dict(sources=before,sources_after=after,sources_unchanged=unchanged,source_scope='project source tree plus explicit entry; arbitrary external imports not enumerated',source_sha256=sha(source),compiler_sha256=sha(tc/'升/四方鼎'),clang_sha256=sha(clang),exit_code=p.returncode,timed_out=timed_out,timeout_seconds=a.timeout_seconds,seconds=time.monotonic()-t,stdout=p.stdout.decode('utf-8',errors='replace'),stderr=p.stderr.decode('utf-8',errors='replace'),binary_sha256=sha(out) if out.is_file() else None)
    Path(str(out)+'.编译.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'exit_code':p.returncode,'output':str(out),'binary_sha256':receipt['binary_sha256']},ensure_ascii=False))
    return 124 if timed_out else (70 if not unchanged else p.returncode)
if __name__=='__main__':raise SystemExit(main())
