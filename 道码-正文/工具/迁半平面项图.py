"""Rewrite frozen elaborated proof records as DaoCode construction steps.

This is a migration utility, not runtime proof business or a verifier.
The emitted DaoCode reads no upstream export at run time.
"""
from pathlib import Path
import argparse, hashlib, json

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('--输出',type=Path,required=True,help='新目录；拒绝覆盖既有目录')
args=ap.parse_args()
stage=args.输出.resolve()
if stage.exists():raise SystemExit('拒绝覆盖既有目录：'+str(stage))
stage.mkdir(parents=True)
base=Path(__file__).resolve().parents[1]/'证据/半平面项图'
x=json.loads((base/'原项闭包.json').read_text())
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
for r in sorted(x['levels'],key=lambda r:r['il']):
    if 'succ' in r:levels.append(['后继层',L[r['succ']]])
    else:raise ValueError('Only the actual New.grh level shape is implemented: '+str(r))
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
 '# New.grh：OneSidedBound.lean:239–267；本篇由固定正式导出的精确项结构逐项迁写。',
 '# 实际构造 type/value 项图，不读取原导出，不以 const New.grh 替代本体。',
 '# 只迁本体表达：278个常量声明仍待迁/接核，包含六个原稿辅助证明；不视为新公理。',
 '# 节点改为局部编号；自然数字面保留文字，名字保留str/num层级，宇宙层不压平。',
 '# 图格式与逐节点出处见 ../证据/半平面项图/；不兼充已有七形小核的直接输入。',
]
chunk_names={}
def emit_chunks(prefix,rows,original_ids):
    chunks=[]
    for start in range(0,len(rows),96):
        fn=f'{prefix}段{len(chunks)+1}';chunks.append(fn)
        lines.extend(['',f'益 {q(fn)} {{','    小畜 "果"'])
        for i in range(start,min(start+96,len(rows))):
            row=rows[i];args=[]
            lines.append(f'    # 局部{i} ← 原{original_ids[i]}')
            for j,value in enumerate(row):
                if isinstance(value,list):
                    var=f'层实{i}';lines.append('    小畜 '+q(var)+''.join(' '+q(a) for a in value));args.append(var)
                else:args.append(q(value))
            lines.append('    小畜 '+q(f'节点{i}')+' '+' '.join(args))
            lines.append('    小畜 "果" '+f'节点{i}')
        lines.append('}')
    chunk_names[prefix]=chunks

emit_chunks('原名',names,name_ids)
emit_chunks('原层',levels,level_ids)
emit_chunks('原项',expressions,expr_ids)
lines.extend(['','益 "新半平面项图" {'])
for prefix,field in [('原名','名表'),('原层','层表'),('原项','项表')]:
    chunks=chunk_names[prefix]
    lines.append(f'    召 {chunks[0]} = {q(field)}')
    for fn in chunks[1:]:
        lines.extend([f'    召 {fn} = "后段"',f'    巽 后段 "节点" {{ 小畜 {q(field)} 节点 }}'])
d=x['declaration']['thm']
lines.append('    小畜 "层参"'+''.join(' '+str(N[i]) for i in d['levelParams']))
lines.append('    小畜 "同组"'+''.join(' '+str(N[i]) for i in d['all']))
deps=[N[c['id']] for c in x['constant_dependencies']]
lines.append('    小畜 "待迁常量"'+''.join(' '+str(i) for i in deps))
for k,v in [('格式','道码证明项图/1'),('声明种','thm'),('原声明','New.grh'),('名号',N[d['name']]),('型号',E[d['type']]),('证号',E[d['value']]),('数学核验','未核：声明环境及辅助证明待迁')]:
    lines.append(f'    坎籍 "果" {q(k)} {q(v)}')
for field in ['名表','层表','项表','层参','同组','待迁常量']:
    lines.append(f'    坎籍 "果" {q(field)} {field}')
lines.extend(['}','艮 篇终',''])
(stage/'新半平面项图篇.dao').write_text('\n'.join(lines))
(stage/'半平面项图卷.dao').write_text('''震 卷首 展
# 仅生成已迁的New.grh本体项图；声明环境仍缺，不输出数学通过。
家人 "半平面" "新半平面项图篇.dao"
离 "新半平面项图" 半平面 "新半平面项图"
召 新半平面项图 = "项图"
召 "图文" 【山火贲卦】 序列化 项图
兑 图文
艮 卷终
''')
mapping={'names':name_ids,'levels':level_ids,'expressions':expr_ids,'source_declaration':d,
         'source_commit':'72fead102f663d5c7a407964a13dc0cf9d977207',
         'source_export_sha256':'baf221c81749bf4bcbd6cd56238adfb4e8e780c38ef92d6a7ab458d57df36fc1'}
(stage/'局部编号对照.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'names':len(names),'levels':len(levels),'expressions':len(expressions),'source_lines':len(lines),'source_bytes':(stage/'新半平面项图篇.dao').stat().st_size},ensure_ascii=False))
