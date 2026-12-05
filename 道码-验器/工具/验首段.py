#!/usr/bin/env python3
"""Launch the DAO checker and compare predeclared expectations. No proof business here."""
import argparse, datetime, hashlib, json, platform, subprocess, tempfile, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CODES = {'accepted':0,'invalid':1,'unsupported':2,'incomplete':3,'input-error':4,'policy-rejected':5,'execution-error':6}
BUDGET_FLAGS = {'term_depth': '--项深', 'input_nodes': '--输入节点',
                'generated_nodes': '--生成节点', 'declaration_steps': '--声明步数'}

def budget_args(case):
    args = []
    for field, flag in BUDGET_FLAGS.items():
        if field in case:
            args.extend([flag, str(case[field])])
    return args

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_cases(manifest):
    data = json.loads(manifest.read_text())
    cases = data['cases']
    base = data.get('extends')
    if base is None:
        return cases, None
    base_path = ROOT / base
    inherited, _ = load_cases(base_path)
    by_name = {case['name']: case for case in inherited}
    for case in cases:
        previous = by_name.get(case['name'])
        if previous and (case['fixture'], case['sha256']) != (previous['fixture'], previous['sha256']):
            raise ValueError('继承题只能修订预期: ' + case['name'])
        by_name[case['name']] = case
    return list(by_name.values()), digest(base_path)

def 现役清单():
    return next((ROOT/f'试卷/{stage}/清单.json' for stage in ('四十九段','四十八段','四十七段','四十六段','四十五段','四十四段','四十二段','四十一段','三十九段','三十八段','三十七段','三十六段','三十五段','三十四段','三十三段','三十二段','三十一段','二十九段','二十八段','二十七段','二十六段','二十五段','二十四段','二十三段','二十二段','二十一段','二十段','十九段','十八段','十七段','十六段','十五段','十四段','十三段','十二段','十一段','十段','九段','八段','七段','六段','五段','四段','三段','二段','首段') if (ROOT/f'试卷/{stage}/清单.json').exists()),ROOT/'试卷/首段/清单.json')

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--compiled',type=Path,help='已由同源DAO编成的四方鼎程序；省略即用仓内固定香炉')
    ap.add_argument('--output',type=Path,help='新回单目录，默认新建tmp；不会覆写已有目录')
    ap.add_argument('--manifest',type=Path,help='指定题集清单；默认最新阶段题集')
    ap.add_argument('--case',action='append',help='只跑指定清单名，可重复')
    args=ap.parse_args()
    out=args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix='dao-riemann-first-'))
    if args.output:out.mkdir(parents=True,exist_ok=False)
    current=现役清单()
    manifest=args.manifest.resolve(strict=True) if args.manifest else (current if current.exists() else ROOT/'试卷/首段/清单.json')
    cases, base_digest = load_cases(manifest)
    if args.case:
        selected=set(args.case);known={c['name'] for c in cases}
        if not selected <= known:ap.error('未知题名: '+str(selected-known))
        cases=[c for c in cases if c['name'] in selected]
    if args.compiled:
        engine=args.compiled.resolve(strict=True);cmd=[str(engine)];backend='sifang-compiled'
    else:
        got=subprocess.run(['sh',str(ROOT/'香炉成品/取用.sh')],capture_output=True,text=True,check=True)
        engine=Path(got.stdout.strip());cmd=[str(engine),str(ROOT/'源码/核验导出.dao')];backend='xianglu-frozen'
    sources={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'源码').rglob('*.dao'))}
    receipt=dict(schema=2,source_binding='interpreted source files' if not args.compiled else 'observed source snapshot; binary binding requires the separate compilation receipt',created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),backend=backend,system=platform.system(),machine=platform.machine(),engine_sha256=digest(engine),sources=sources,manifest_sha256=digest(manifest),timeout_seconds=90,cases=[])
    if base_digest is not None:
        receipt['base_manifest_sha256'] = base_digest
    for c in cases:
        fixture=ROOT/c['fixture']
        if digest(fixture)!=c['sha256']:raise RuntimeError('输入签不合: '+c['name'])
        flags = ['--公理许可', c['axiom_policy']] if 'axiom_policy' in c else []
        flags.extend(budget_args(c))
        started=time.monotonic();timed_out=False
        try:
            p=subprocess.run(cmd+[str(fixture.resolve()), *flags],capture_output=True,timeout=90)
            stdout,stderr,code=p.stdout,p.stderr,p.returncode
        except subprocess.TimeoutExpired as e:
            stdout,stderr,code=e.stdout or b'',e.stderr or b'',None;timed_out=True
        report=None
        try:report=json.loads(stdout)
        except (ValueError,UnicodeError):pass
        fields = {'code','status','reason','line','checked','fragment'}
        if 'axiom_policy' in c:
            fields.update(('permitted_axioms', 'used_axioms'))
        budgets = BUDGET_FLAGS.keys() & c.keys()
        fields.update(budgets)
        valid = isinstance(report, dict) and set(report) == fields
        if valid:
            valid = all(report[k] == c[k] for k in budgets)
        if valid and 'axiom_policy' in c:
            valid = report['permitted_axioms'] == c['axiom_policy'].split(',') and report['used_axioms'] == c['used_axioms']
        passed=not timed_out and code==0 and not stderr and valid and report['status']==c['expected'] and report['code']==CODES[c['expected']]
        if passed and c['checked'] is not None:passed=report['checked']==c['checked']
        if passed and 'line' in c:passed=report['line']==c['line']
        if passed and 'reason' in c:passed=report['reason']==c['reason']
        stdout_name=c['name']+'.stdout';stderr_name=c['name']+'.stderr'
        (out/stdout_name).write_bytes(stdout);(out/stderr_name).write_bytes(stderr)
        receipt['cases'].append(dict(name=c['name'],fixture=c['fixture'],input_sha256=c['sha256'],expected=c['expected'],command=['<compiled-checker>',c['fixture'], *flags] if args.compiled else ['<bundled-xianglu>','源码/核验导出.dao',c['fixture'], *flags],exit_code=code,timed_out=timed_out,stdout=stdout_name,stderr=stderr_name,stdout_sha256=hashlib.sha256(stdout).hexdigest(),stderr_sha256=hashlib.sha256(stderr).hexdigest(),result=report,seconds=round(time.monotonic()-started,6),passed=bool(passed)))
        print(c['name'], 'PASS' if passed else 'FAIL',flush=True)
    receipt['sources_after']={str(p.relative_to(ROOT)):digest(p) for p in sorted((ROOT/'源码').rglob('*.dao'))}
    receipt['sources_unchanged']=sources==receipt['sources_after']
    receipt['passed']=all(c['passed'] for c in receipt['cases']) and receipt['sources_unchanged'];receipt['total']=len(cases)
    (out/'回单.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(dict(passed=receipt['passed'],total=len(cases),evidence=str(out)),ensure_ascii=False))
    return 0 if receipt['passed'] else 1
if __name__=='__main__':raise SystemExit(main())
