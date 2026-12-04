#!/usr/bin/env python3
"""Tiny synthetic structure fixtures; no compiler or mathematical verification claim."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch


HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
if not __debug__:
    raise SystemExit("身份试卷禁止 Python 优化模式。")
spec = importlib.util.spec_from_file_location('bundle_checker_candidate', HERE / '核正文合订.py')
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


def fixture(kind='def'):
    decl_a = {'all': [1], 'levelParams': [], 'name': 1, 'type': 10, 'value': 20}
    decl_b = {'all': [2], 'levelParams': [], 'name': 2, 'type': 10, 'value': 10}
    if kind == 'def':
        decl_b.update(hints='abbrev', safety='safe')
    sources, mappings, graphs = [], [], []
    for name, dkind, decl, ids, exprs, dependencies in (
        ('A', 'thm', decl_a, [1, 2], [{'ie': 10, 'sort': 0}, {'ie': 20, 'const': {'name': 2, 'us': []}}], [2]),
        ('B', kind, decl_b, [2], [{'ie': 10, 'sort': 0}], []),
    ):
        expression_ids = [row['ie'] for row in exprs]
        name_ids = [0, *ids]
        names = [{'in': ident, 'str': {'pre': 0, 'str': {1: 'A', 2: 'B'}[ident]}} for ident in ids]
        source = {'declaration': {dkind: decl}, 'declarations': [{dkind: decl}],
                  'names': names, 'levels': [], 'expressions': exprs,
                  'constant_dependencies': [{'id': ident} for ident in dependencies]}
        mapping = {'names': name_ids, 'levels': [0], 'expressions': expression_ids,
                   'source_declaration': copy.deepcopy(decl)}
        graph = {'格式': '道码证明项图/1', '声明种': dkind, '原声明': name,
                 '名号': name_ids.index(decl['name']), '型号': 0,
                 '值号' if dkind == 'def' else '证号': expression_ids.index(decl['value']),
                 '数学核验': '未核：声明环境及辅助证明待迁',
                 '名表': [['匿名'], *[['字名', 0, {1: 'A', 2: 'B'}[ident]] for ident in ids]],
                 '层表': [['零层']], '项表': [['宇宙', 0]] + ([['常量', 2, []]] if name == 'A' else []),
                 '层参': [], '同组': [name_ids.index(decl['name'])],
                 '待迁常量': [name_ids.index(ident) for ident in dependencies]}
        if dkind == 'def':
            mapping['source_declaration_kind'] = 'def'
            graph.update(hints=decl['hints'], safety=decl['safety'])
        sources.append(source)
        mappings.append(mapping)
        graphs.append(graph)
    keys = [json.dumps([['字名', name]], ensure_ascii=False, separators=(',', ':')) for name in ('A', 'B')]
    bundle = {'格式': '道码证明合订/1', '图列': graphs, '声明名键': keys,
              '内接': [[0, 2, 1]], '外缺': [], '外部名键': [], '拓扑序': [1, 0],
              '数学核验': '已表达未核；内部只接声明，外部仍待迁；非数学通过'}
    ledger = {'declarations': [{'name_id': 2, 'kind': kind, 'metadata': copy.deepcopy(decl_b),
                                'internal_this_bundle': True, 'body_in_extracted_bundle': True}],
              'found_count': 1, 'missing_count': 0, 'missing': [], 'internal_count': 1, 'external_count': 0}
    return {'sources': sources, 'mappings': mappings, 'bundle': bundle, 'ledger': ledger}


def run_case(label, data, error_contains=None):
    with tempfile.TemporaryDirectory(prefix='daoma-declaration-identity-') as temp:
        root = Path(temp).resolve()
        for i, (source, mapping) in enumerate(zip(data['sources'], data['mappings'])):
            checker.write_json(root / f'source-{i}.json', source)
            checker.write_json(root / f'mapping-{i}.json', mapping)
        checker.write_json(root / 'ledger.json', data['ledger'])
        (root / 'business.dao').write_text('结构夹具，不声称经过四方编译。\n')
        # The subprocess is mocked below: these bytes are only the identity checked artifact.
        (root / 'fixture-bin').write_bytes(b'synthetic identity test artifact\n')
        checker.write_json(root / 'lock.json', {'sources': {'business.dao': checker.sha(root / 'business.dao')}})
        checker.write_json(root / 'fixture-bin.编译.json', {
            'exit_code': 0, 'timed_out': False, 'binary_sha256': checker.sha(root / 'fixture-bin'),
            'source_sha256': checker.sha(root / 'business.dao'), 'seconds': 0, 'timeout_seconds': 1,
            'compiler_sha256': 'fixture-only', 'clang_sha256': 'fixture-only'})
        config = {'binary': 'fixture-bin', 'entry': 'business.dao', 'business_sources': ['business.dao'],
                  'build_source_lock': 'lock.json', 'ledger': 'ledger.json',
                  'graphs': [{'name': name, 'source': f'source-{i}.json', 'mapping': f'mapping-{i}.json'}
                             for i, name in enumerate(('A', 'B'))],
                  'expected': {'unique_source_expressions': 2, 'materialized_graph_expressions': 3,
                               'internal_links': 1, 'external_unique_names': 0}}
        checker.write_json(root / 'config.json', config)
        out = root / 'out'
        out.mkdir()
        stdout = json.dumps([0, data['bundle'], '结构合订成功；数学核验未完成'], ensure_ascii=False).encode()
        completed = subprocess.CompletedProcess([], 0, stdout=stdout, stderr=b'')
        caught = None
        result = {}
        with patch.object(checker.subprocess, 'run', return_value=completed), \
             patch.object(checker.subprocess, 'check_output', return_value='fixture: native-library inspection excluded'):
            try:
                checker.verify(SimpleNamespace(配置=root / 'config.json'), root, out, result)
            except (ValueError, AssertionError, KeyError) as exc:
                caught = exc
        if error_contains is None:
            assert caught is None, (label, caught)
            assert result['counts'] == config['expected']
        else:
            assert caught is not None and error_contains in str(caught), (label, caught, error_contains)
        return {'case': label, 'result': 'pass', 'expected': 'accept' if error_contains is None else 'reject',
                **({'rejection': str(caught)} if caught is not None else {})}


def main():
    results = [run_case('legacy thm graph shape remains accepted', fixture('thm')),
               run_case('thm calls safe abbrev def', fixture())]
    def check(label, mutate, expected):
        data = fixture()
        mutate(data)
        results.append(run_case(label, data, expected))
    check('def graph cannot claim thm', lambda x: x['bundle']['图列'][1].update(声明种='thm'), '图声明种')
    check('def graph cannot claim axiom', lambda x: x['bundle']['图列'][1].update(声明种='axiom'), '图声明种')
    check('def mapping must carry kind', lambda x: x['mappings'][1].pop('source_declaration_kind'), '映射声明种')
    check('def mapping cannot claim thm', lambda x: x['mappings'][1].update(source_declaration_kind='thm'), '映射声明种')
    check('def ledger cannot claim thm', lambda x: x['ledger']['declarations'][0].update(kind='thm'), 'ledger 声明种')
    check('def ledger cannot claim axiom', lambda x: x['ledger']['declarations'][0].update(kind='axiom'), 'ledger 声明种')
    check('def body uses value field', lambda x: x['bundle']['图列'][1].update({'证号': x['bundle']['图列'][1].pop('值号')}), '字段不符')
    check('def value root must be an in-range index', lambda x: x['bundle']['图列'][1].update(值号=1), '局部索引越界')
    check('def graph hints are exact', lambda x: x['bundle']['图列'][1].update(hints='regular'), 'hints/safety')
    check('def graph safety is exact', lambda x: x['bundle']['图列'][1].update(safety='unsafe'), 'hints/safety')
    check('unencountered source hints rejected', lambda x: x['sources'][1]['declaration']['def'].update(hints='regular'), 'abbrev/safe')
    check('unencountered source safety rejected', lambda x: x['sources'][1]['declaration']['def'].update(safety='unsafe'), 'abbrev/safe')
    check('full mapping metadata checked', lambda x: x['mappings'][1]['source_declaration'].update(value=20), '映射声明不符')
    check('full ledger metadata checked', lambda x: x['ledger']['declarations'][0]['metadata'].update(value=20), 'metadata')
    check('axiom source not accepted as definition',
          lambda x: x['sources'][1].update(declaration={'axiom': x['sources'][1]['declaration']['def']}), 'thm/def')
    print(json.dumps({'scope': 'synthetic structural verification only; subprocess/compiler/native inspection mocked',
                      'passed': len(results), 'cases': results}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
