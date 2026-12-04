"""Independent correspondence checks; not a mathematical proof kernel."""
def verify_graph(graph,source,mapping):
    if not __debug__:
        raise RuntimeError('项图对应依赖断言核对，禁止 Python -O / PYTHONOPTIMIZE。')
    N=mapping['names'];L=mapping['levels'];E=mapping['expressions']
    ns={r['in']:r for r in source['names']}
    ls={r['il']:r for r in source['levels']}
    es={r['ie']:r for r in source['expressions']}
    assert set(source['declaration']) in ({'thm'},{'def'})
    kind=next(iter(source['declaration']))
    d=source['declaration'][kind]
    expected={'name','type','value','levelParams','all'}
    value_field='证号'
    if kind=='def':
        expected|={'hints','safety'}
        assert d['hints']=='abbrev' and d['safety']=='safe'
        assert graph['hints']==d['hints'] and graph['safety']==d['safety']
        assert mapping['source_declaration_kind']==kind
        assert '证号' not in graph
        value_field='值号'
    else:
        assert not {'值号','hints','safety'} & set(graph)
    assert set(d)==expected
    assert mapping['source_declaration']==d
    assert graph['格式']=='道码证明项图/1'
    assert graph['声明种']==kind
    assert N[graph['名号']]==d['name']
    assert [N[i] for i in graph['同组']]==d['all']
    assert E[graph['型号']]==d['type'] and E[graph[value_field]]==d['value']
    assert [N[i] for i in graph['层参']]==d['levelParams']
    assert graph['名表'][0]==['匿名'] and graph['层表'][0]==['零层']
    assert len(graph['名表'])==len(N) and len(graph['层表'])==len(L) and len(graph['项表'])==len(E)
    for i,row in enumerate(graph['名表'][1:],1):
        tag,pre,v=row;assert type(pre)is int and 0<=pre<i
        if tag=='字名':assert type(v)is str;old={'in':N[i],'str':{'pre':N[pre],'str':v}}
        elif tag=='数名':assert type(v)is int;old={'in':N[i],'num':{'pre':N[pre],'i':v}}
        else:raise AssertionError(row)
        assert old==ns[N[i]],(i,old)
    params=graph['层参']
    assert all(type(n)is int and 0<n<len(N) for n in params)
    assert len(set(params))==len(params)
    paramkeys=[tuple(tuple(x) for x in structural_name(graph,n)) for n in params]
    assert len(set(paramkeys))==len(paramkeys)
    for i,row in enumerate(graph['层表'][1:],1):
        assert len(row)==2
        tag,pre=row
        assert type(pre)is int
        if tag=='后继层':
            assert 0<=pre<i
            original={'il':L[i],'succ':L[pre]}
        elif tag=='参数层':
            assert pre in params and 0<pre<len(N)
            original={'il':L[i],'param':N[pre]}
        else:raise AssertionError(row)
        assert original==ls[L[i]]
    direct=set()
    for i,row in enumerate(graph['项表']):
        tag=row[0];old={'ie':E[i]};children=[]
        if tag=='绑定':assert len(row)==2;old['bvar']=row[1]
        elif tag=='宇宙':assert len(row)==2;old['sort']=L[row[1]]
        elif tag=='自然字面':assert len(row)==2 and type(row[1])is str;old['natVal']=row[1]
        elif tag=='常量':
            assert len(row)==3 and type(row[2])is list
            old['const']={'name':N[row[1]],'us':[L[u] for u in row[2]]};direct.add(N[row[1]])
        elif tag=='应用':
            assert len(row)==3;children=row[1:]
            old['app']={'fn':E[row[1]],'arg':E[row[2]]}
        elif tag in ('抽象','全称'):
            assert len(row)==5;children=row[2:4]
            old['lam' if tag=='抽象' else 'forallE']={'name':N[row[1]],'type':E[row[2]],'body':E[row[3]],'binderInfo':row[4]}
        elif tag=='局部':
            assert len(row)==6 and type(row[5])is int and row[5] in (0,1);children=row[2:5]
            old['letE']={'name':N[row[1]],'type':E[row[2]],'value':E[row[3]],'body':E[row[4]],'nondep':bool(row[5])}
        else:raise AssertionError(row)
        assert all(type(c)is int and 0<=c<i for c in children),(i,children)
        assert old==es[E[i]],(i,old,es[E[i]])
    pending=[N[i] for i in graph['待迁常量']]
    assert len(pending)==len(set(pending))
    assert direct==set(pending)=={r['id'] for r in source['constant_dependencies']}
    assert d['name'] not in direct
    assert graph['数学核验']=='未核：声明环境及辅助证明待迁'
    return {'expressions':len(E),'names':len(N),'levels':len(L),'constants':len(direct),'exact':True}

def structural_name(graph,n):
    path=[]
    while n:
        tag,pre,value=graph['名表'][n]
        assert tag in ('字名','数名') and 0<=pre<n
        path.append([tag,value]);n=pre
    return list(reversed(path))
