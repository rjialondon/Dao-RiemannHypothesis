"""Rewrite frozen elaborated proof records as DaoCode construction steps.

This is a migration utility, not runtime proof business or a verifier.
The emitted DaoCode reads no upstream export at run time.
"""
from pathlib import Path
import argparse, hashlib, json

if not __debug__:
    raise SystemExit('迁写工具依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。')

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--输出',type=Path,required=True,help='新目录；拒绝覆盖既有目录')
ap.add_argument('--原图',type=Path,required=True)
ap.add_argument('--原名',required=True)
ap.add_argument('--益名',required=True,help='本图独有的道码益名')
ap.add_argument('--证据',default='半平面六辅',help='本图回单子目录，仅写源码注释')
ap.add_argument('--原稿',default='OneSidedBound.lean:239–267',help='当前声明原稿位置，仅写来源注释')
args=ap.parse_args()
if '\n' in args.证据 or '\r' in args.证据:raise SystemExit('证据目录不得含换行')
if '\n' in args.原稿 or '\r' in args.原稿:raise SystemExit('原稿位置不得含换行')
stage=args.输出.resolve()
if stage.exists():raise SystemExit('拒绝覆盖既有目录：'+str(stage))
stage.mkdir(parents=True)
import re
if re.fullmatch(r'[\w]+',args.益名) is None:raise SystemExit('益名须为单个文字标识')
x=json.loads(args.原图.read_text())
if set(x['declaration']) not in ({'thm'},{'def'}):
    raise SystemExit('当前仅迁已遇到的thm与def声明，不把其他身份改作定理')
kind=next(iter(x['declaration']))
d=x['declaration'][kind]
expected_fields={'name','type','value','levelParams','all'}
if kind=='def':
    expected_fields|={'hints','safety'}
    if d.get('hints')!='abbrev' or d.get('safety')!='safe':
        raise SystemExit('当前定义只承接实际遇到的abbrev/safe形，其他定义仍待按原稿补接')
if set(d)!=expected_fields:raise SystemExit('原声明字段未完整承接或多出未知字段')
raw_names={r['in']:r for r in x['names']}
def display_name(n):
    if n==0:return ''
    r=raw_names[n];a=r.get('str',r.get('num'));p=display_name(a['pre'])
    return (p+'.' if p else '')+str(a.get('str',a.get('i')))
if display_name(d['name'])!=args.原名:raise SystemExit('原声明名字不合')
q=lambda x:json.dumps(x,ensure_ascii=False)
name_ids=[0]+sorted(r['in'] for r in x['names'])
level_ids=[0]+sorted(r['il'] for r in x['levels'])
expr_ids=sorted(r['ie'] for r in x['expressions'])
N={old:i for i,old in enumerate(name_ids)}
L={old:i for i,old in enumerate(level_ids)}
E={old:i for i,old in enumerate(expr_ids)}
names=[['匿名']]
for r in sorted(x['names'],key=lambda r:r['in']):
    if 'str' in r:
        a=r['str'];names.append(['字名',N[a['pre']],a['str']])
    elif 'num' in r:
        a=r['num'];names.append(['数名',N[a['pre']],a['i']])
    else:raise ValueError(r)
levels=[['零层']]
params=d['levelParams']
if len(set(params))!=len(params) or any(type(n)is not int or n<=0 or n not in N for n in params):
    raise ValueError('声明层参必须是不同的非匿名名字')
for r in sorted(x['levels'],key=lambda r:r['il']):
    if set(r)=={'il','succ'}:
        pre=L[r['succ']]
        if pre>=len(levels):raise ValueError('后继层必须引用前序层')
        levels.append(['后继层',pre])
    elif set(r)=={'il','param'}:
        if r['param'] not in params:raise ValueError('层参数未列入本声明层参')
        levels.append(['参数层',N[r['param']]])
    else:raise ValueError('本轮仅迁实际出现的后继层、参数层：'+str(r))
expressions=[]
for r in sorted(x['expressions'],key=lambda r:r['ie']):
    if 'bvar' in r:a=['绑定',r['bvar']]
    elif 'sort' in r:a=['宇宙',L[r['sort']]]
    elif 'const' in r:
        b=r['const'];a=['常量',N[b['name']],[L[i] for i in b['us']]]
    elif 'natVal' in r:a=['自然字面',r['natVal']]
    elif 'app' in r:
        b=r['app'];a=['应用',E[b['fn']],E[b['arg']]]
    elif 'lam' in r or 'forallE' in r:
        k='lam' if 'lam' in r else 'forallE';b=r[k]
        assert set(b)=={'name','type','body','binderInfo'}
        a=['抽象' if k=='lam' else '全称',N[b['name']],E[b['type']],E[b['body']],b['binderInfo']]
    elif 'letE' in r:
        b=r['letE'];assert set(b)=={'name','type','value','body','nondep'}
        assert type(b['nondep']) is bool
        a=['局部',N[b['name']],E[b['type']],E[b['value']],E[b['body']],int(b['nondep'])]
    else:raise ValueError(r)
    expressions.append(a)

lines=[
 '震 篇首 展',
 '# Apache-2.0；改写自 lsernau/grh-lean@72fead102f663d5c7a407964a13dc0cf9d977207。',
 f'# {args.原名}：固定正式导出的精确项结构逐项迁写；原稿根在{args.原稿}。',
 '# 实际构造 type/value 项图，不读取原导出，不以自身const替代本体。',
 '# 只迁本体表达；所引常量仍须接入声明环境并核验，不视为新公理。',
 '# 节点改为局部编号；自然数字面保留文字，名字保留str/num层级，宇宙层不压平。',
 f'# 图格式见正文证据/半平面项图；本图编号出处见证据/{args.证据}；数学核验另记。',
]
chunk_names={}
def emit_chunks(prefix,rows,original_ids):
    chunks=[]
    for start in range(0,len(rows),96):
        fn=f'{args.益名}{prefix}段{len(chunks)+1}';chunks.append(fn)
        lines.extend(['',f'益 {q(fn)} {{','    小畜 "果"'])
        for i in range(start,min(start+96,len(rows))):
            row=rows[i];operands=[]
            lines.append(f'    # 局部{i} ← 原{original_ids[i]}')
            for j,value in enumerate(row):
                if isinstance(value,list):
                    var=f'层实{i}';lines.append('    小畜 '+q(var)+''.join(' '+q(a) for a in value));operands.append(var)
                else:operands.append(q(value))
            lines.append('    小畜 '+q(f'节点{i}')+' '+' '.join(operands))
            lines.append('    小畜 "果" '+f'节点{i}')
        lines.append('}')
    chunk_names[prefix]=chunks

emit_chunks('原名',names,name_ids)
emit_chunks('原层',levels,level_ids)
emit_chunks('原项',expressions,expr_ids)
lines.extend(['',f'益 {q(args.益名)} {{'])
for prefix,field in [('原名','名表'),('原层','层表'),('原项','项表')]:
    chunks=chunk_names[prefix]
    lines.append(f'    召 {chunks[0]} = {q(field)}')
    for fn in chunks[1:]:
        lines.extend([f'    召 {fn} = "后段"',f'    巽 后段 "节点" {{ 小畜 {q(field)} 节点 }}'])
lines.append('    小畜 "层参"'+''.join(' '+str(N[i]) for i in d['levelParams']))
lines.append('    小畜 "同组"'+''.join(' '+str(N[i]) for i in d['all']))
deps=[N[c['id']] for c in x['constant_dependencies']]
lines.append('    小畜 "待迁常量"'+''.join(' '+str(i) for i in deps))
value_field='证号' if kind=='thm' else '值号'
for k,v in [('格式','道码证明项图/1'),('声明种',kind),('原声明',args.原名),('名号',N[d['name']]),('型号',E[d['type']]),(value_field,E[d['value']]),('数学核验','未核：声明环境及辅助证明待迁')]:
    lines.append(f'    坎籍 "果" {q(k)} {q(v)}')
if kind=='def':
    for field in ('hints','safety'):
        lines.append(f'    坎籍 "果" {q(field)} {q(d[field])}')
for field in ['名表','层表','项表','层参','同组','待迁常量']:
    lines.append(f'    坎籍 "果" {q(field)} {field}')
lines.extend(['}','艮 篇终',''])
(stage/(args.益名+'篇.dao')).write_text('\n'.join(lines))
(stage/(args.益名+'卷.dao')).write_text('\n'.join([
 '震 卷首 展',
 '# 仅构造证明表达，数学核验仍未完成。',
 '家人 "原图" '+q(args.益名+'篇.dao'),
 '离 '+q(args.益名)+' 原图 '+q(args.益名),
 '召 '+args.益名+' = "项图"',
 '召 "图文" 【山火贲卦】 序列化 项图',
 '兑 图文',
 '艮 卷终','']))
mapping={'names':name_ids,'levels':level_ids,'expressions':expr_ids,'source_declaration':d,
         'source_commit':'72fead102f663d5c7a407964a13dc0cf9d977207',
         'source_export_sha256':'baf221c81749bf4bcbd6cd56238adfb4e8e780c38ef92d6a7ab458d57df36fc1'}
if kind=='def':mapping['source_declaration_kind']=kind
(stage/'局部编号对照.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'names':len(names),'levels':len(levels),'expressions':len(expressions),'source_lines':len(lines),'source_bytes':(stage/(args.益名+'篇.dao')).stat().st_size},ensure_ascii=False))
