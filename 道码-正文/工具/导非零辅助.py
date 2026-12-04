#!/usr/bin/env python3
"""Local investigation: merge frozen real dependency cone with actual DaoCode graph 10.
No original target expression/declaration or number map is an input.
Not a general format adapter. This fixture covers only the observed node forms.
"""
import argparse, copy, hashlib, json
from pathlib import Path

if not __debug__:
    raise SystemExit("本工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。")
TARGET='New.LFunction_ne_zero_of_primeRemainder_le._simp_1_1'

def key(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def generate(graph_path, environment_path, output_dir, bad=False):
    out=[]; nt={};lt={};et={}; nrows={0:None}; lrows={0:None}
    em={}; nc=1;lc=1;ec=0; names={0:''}; decls=[]
    def add_expr(body):
        nonlocal ec
        k=key(body)
        if k in et:return et[k]
        i=ec;ec+=1;et[k]=i;out.append(dict(body,ie=i));return i
    def remap(x):
        if isinstance(x,list):return [remap(y) for y in x]
        if not isinstance(x,dict):return x
        y={}
        for k,v in x.items():
            if k in ('type','value','rhs','fn','arg','body','struct') and type(v) is int:y[k]=em[v]
            else:y[k]=remap(v)
        return y
    for line in environment_path.open():
        r=json.loads(line)
        if 'meta' in r:
            r['meta']['exporter']={'name':'frozen-dependency-cone-plus-daocode-graph-probe','version':'0.1.0'}
            out.append(r)
        elif 'in' in r:
            i=r['in'];body={k:v for k,v in r.items() if k!='in'}
            assert i==nc and key(body) not in nt
            nc+=1;nt[key(body)]=i;nrows[i]=body;out.append(r)
            v=next(iter(body.values())); names[i]=(names[v['pre']]+'.' if v['pre'] else '')+str(v.get('str',v.get('i')))
        elif 'il' in r:
            i=r['il'];body={k:v for k,v in r.items() if k!='il'}
            assert i==lc and key(body) not in lt
            lc+=1;lt[key(body)]=i;lrows[i]=body;out.append(r)
        elif 'ie' in r:
            i=r.pop('ie');em[i]=add_expr(remap(r))
        else:
            assert TARGET not in key(r)
            out.append(remap(r)); k=next(iter(r));v=r[k]
            ids=[d['name'] for d in v['types']+v['ctors']+v['recs']] if k=='inductive' else [v['name']]
            decls.append({'kind':k,'names':[names[i] for i in ids]})
    assert TARGET not in names.values()
    g=copy.deepcopy(json.loads(graph_path.read_text())[1]['图列'][10])
    assert g['原声明']==TARGET and g['声明种']=='thm'
    if bad:
        assert g['项表'][40]==['应用',35,39]
        g['项表'][40]=['绑定',0] # h : NeZero n, not a proof of the required propositional equality
    gm={0:0};gl={0:0};ge={}
    for i,row in enumerate(g['名表'][1:],1):
        tag,p,v=row; body={'str':{'pre':gm[p],'str':v}} if tag=='字名' else {'num':{'pre':gm[p],'i':v}}
        assert tag in ('字名','数名')
        k=key(body)
        if k not in nt:nt[k]=nc;out.append(dict(body,**{'in':nc}));nc+=1
        gm[i]=nt[k]
    for i,row in enumerate(g['层表'][1:],1):
        tag,v=row
        if tag=='参数层':body={'param':gm[v]}
        elif tag=='后继层':body={'succ':gl[v]}
        else:raise ValueError(row)
        k=key(body)
        if k not in lt:lt[k]=lc;out.append(dict(body,il=lc));lc+=1
        gl[i]=lt[k]
    for i,row in enumerate(g['项表']):
        tag,*v=row
        if tag=='绑定':body={'bvar':v[0]}
        elif tag=='宇宙':body={'sort':gl[v[0]]}
        elif tag=='常量':body={'const':{'name':gm[v[0]],'us':[gl[u] for u in v[1]]}}
        elif tag=='应用':body={'app':{'fn':ge[v[0]],'arg':ge[v[1]]}}
        elif tag=='自然字面':body={'natVal':v[0]}
        elif tag in ('抽象','全称'):
            body={('lam' if tag=='抽象' else 'forallE'):{'name':gm[v[0]],'type':ge[v[1]],'body':ge[v[2]],'binderInfo':v[3]}}
        else:raise ValueError(row)
        ge[i]=add_expr(body)
    thm={'name':gm[g['名号']],'type':ge[g['型号']],'value':ge[g['证号']], 'levelParams':[gm[n] for n in g['层参']], 'all':[gm[n] for n in g['同组']]}
    assert thm['name'] not in names # original target never installed in the environment
    out.append({'thm':thm})
    dest=output_dir/('bad-proof.ndjson' if bad else 'actual-daocode.ndjson')
    dest.write_text(''.join(key(r)+'\n' for r in out))
    return {'input':str(dest),'sha256':sha(dest),'bytes':dest.stat().st_size,'environment_declarations':decls,'counts':{'upstream_declaration_records':len(decls),'target_declaration_records':1,'name_records':nc-1,'level_records':lc-1,'expression_records':ec},'target':thm,'graph_to_export':{'names':gm,'levels':gl,'expressions':ge},'mutation':{'graph_row':40,'before':['应用',35,39],'after':['绑定',0]} if bad else None}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--graph',required=True,type=Path)
    parser.add_argument('--environment',required=True,type=Path)
    parser.add_argument('--output-dir',required=True,type=Path)
    args=parser.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=False)
    receipt={'source_graph_path':str(args.graph),'source_graph_sha256':sha(args.graph),'graph_index':10,'dependency_path':str(args.environment),'dependency_sha256':sha(args.environment),'positive':generate(args.graph,args.environment,args.output_dir),'negative':generate(args.graph,args.environment,args.output_dir,True)}
    (args.output_dir/'adapter-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    cfg={'export_file_path':'','use_stdin':False,'permitted_axioms':['propext'],'unpermitted_axiom_hard_error':True,'unsafe_permit_all_axioms':False,'num_threads':1,'stack_size_bytes':33554432,'nat_extension':True,'string_extension':True,'pp_declars':[TARGET],'unknown_pp_declar_hard_error':True,'pp_to_stdout':True,'print_success_message':True,'print_axioms':True}
    for label in ('positive','negative'):
        cfg['export_file_path']=Path(receipt[label]['input']).name
        (args.output_dir/(label+'-nanoda-config.json')).write_text(json.dumps(cfg,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({label:{k:v for k,v in receipt[label].items() if k in ('bytes','counts','target','sha256')} for label in ('positive','negative')},ensure_ascii=False,indent=2))
