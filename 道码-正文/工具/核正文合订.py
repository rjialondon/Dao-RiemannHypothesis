#!/usr/bin/env python3
"""配置驱动的正文独件复验：逐字段对应、声明连接与原编号合并；非数学核验。"""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def verify(args, r, out, result):
    from 项图对应 import verify_graph, structural_name

    config = read_json(args.配置)
    def project_path(value):
        require(isinstance(value, str) and value, '项目路径必须为非空字符串')
        relative = Path(value)
        require(not relative.is_absolute() and '..' not in relative.parts, '只接受仓根相对路径：' + value)
        path = (r / relative).resolve()
        require(path.is_relative_to(r), '项目路径越出仓根：' + value)
        require(path.is_file(), '文件不存在：' + value)
        return path
    def relative(path):
        return path.relative_to(r).as_posix()
    def snapshot(paths):
        return {relative(path): sha(path) for path in paths}

    binary = project_path(config['binary'])
    entry = project_path(config['entry'])
    business = [project_path(value) for value in config['business_sources']]
    require(business and len(set(business)) == len(business), 'business_sources 为空或重复')
    require(entry in business, 'entry 必须在 business_sources 中')
    lock_path = project_path(config['build_source_lock'])
    compile_path = binary.with_name(binary.name + '.编译.json')
    require(compile_path.is_file(), '缺编译回单：' + relative(compile_path))
    specs = config['graphs']
    require(isinstance(specs, list) and specs, 'graphs 必须为非空列表')
    names = [spec['name'] for spec in specs]
    require(all(isinstance(name, str) and name for name in names) and len(set(names)) == len(names), '图名为空或重复')
    source_paths = [project_path(spec['source']) for spec in specs]
    mapping_paths = [project_path(spec['mapping']) for spec in specs]
    ledger_path = project_path(config['ledger'])
    input_paths = [*source_paths, *mapping_paths, ledger_path, lock_path, compile_path]
    # Take hashes before parsing the inputs; main() checks the same paths again
    # after all verification, so the receipt cannot silently describe later bytes.
    result['sources'] = snapshot(business)
    result['correspondence_inputs'] = snapshot(input_paths)
    locked = read_json(lock_path)['sources']
    require(isinstance(locked, dict), 'build_source_lock.sources 必须为字典')
    require(result['sources'] == locked, '测前业务源码与编前源码锁不一致')
    compiled = read_json(compile_path)
    require(compiled['exit_code'] == 0 and compiled['timed_out'] is False, '编译回单未通过')
    require(sha(binary) == compiled['binary_sha256'], '成品与编译回单 SHA 不同')
    require(sha(entry) == compiled['source_sha256'], '入口与编译回单 SHA 不同')
    sources = [read_json(path) for path in source_paths]
    mappings = [read_json(path) for path in mapping_paths]
    ledger = read_json(ledger_path)
    expected_keys = {'unique_source_expressions', 'materialized_graph_expressions', 'internal_links', 'external_unique_names'}
    expected = config['expected']
    require(isinstance(expected, dict) and set(expected) == expected_keys, 'expected 必须含且仅含四项结构计数')
    require(all(type(value) is int and value >= 0 for value in expected.values()), 'expected 计数须为非负整数')

    single = out / '独件'
    single.mkdir()
    require(not list(single.iterdir()), '独件目录必须为空')
    exe = single / binary.name
    shutil.copy2(binary, exe)
    require(sha(exe) == compiled['binary_sha256'], '独件复制后 SHA 不同')
    timeout = config.get('run_timeout_seconds', 60)
    require(type(timeout) in (int, float) and 0 < timeout <= 3600, '运行超时须在 (0,3600] 秒内')
    started = time.monotonic()
    try:
        process = subprocess.run([str(exe)], cwd=single, env={'PATH': '/nonexistent'}, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as exc:
        (out / '合订.stdout.json').write_bytes(exc.stdout or b'')
        (out / '合订.stderr.txt').write_bytes(exc.stderr or b'')
        result.update(run_timed_out=True, run_seconds=time.monotonic() - started)
        raise
    result.update(run_exit=process.returncode, run_seconds=time.monotonic() - started, run_timed_out=False,
                  stdout_bytes=len(process.stdout), stdout_sha256=hashlib.sha256(process.stdout).hexdigest())
    (out / '合订.stdout.json').write_bytes(process.stdout)
    (out / '合订.stderr.txt').write_bytes(process.stderr)
    require(process.returncode == 0 and not process.stderr, '独件运行退出非零或有 stderr')
    reply = json.loads(process.stdout)
    require(isinstance(reply, list) and len(reply) == 3 and type(reply[0]) is int and reply[0] == 0, '合订返回结构不符')
    require(reply[2] == '结构合订成功；数学核验未完成', '返回说明未保留数学未核边界')
    bundle = reply[1]
    require(set(bundle) == {'格式', '图列', '声明名键', '内接', '外缺', '外部名键', '拓扑序', '数学核验'}, '合订字段集合不符')
    require(bundle['格式'] == '道码证明合订/1', '合订格式不符')
    require(bundle['数学核验'] == '已表达未核；内部只接声明，外部仍待迁；非数学通过', '合订数学核验边界不符')
    graphs = bundle['图列']
    require(isinstance(graphs, list) and len(graphs) == len(specs), '实际图数与配置不同')
    graph_fields = {'格式', '声明种', '原声明', '名号', '型号', '证号', '数学核验', '名表', '层表', '项表', '层参', '同组', '待迁常量'}
    unions = {key: {} for key in ('expressions', 'names', 'levels')}
    checks = []
    declaration_kinds, declarations = [], []
    for index, (name, graph, source, mapping) in enumerate(zip(names, graphs, sources, mappings)):
        original = source['declaration']
        require(type(original) is dict and len(original) == 1, name + ' 原声明种类须为唯一一项')
        kind = next(iter(original))
        require(kind in ('thm', 'def'), name + ' 本轮只核实际遇到的 thm/def 声明')
        declaration = original[kind]
        value_field = '值号' if kind == 'def' else '证号'
        fields = (graph_fields - {'证号'}) | {value_field}
        if kind == 'def':
            fields |= {'hints', 'safety'}
        require(set(graph) == fields and graph['原声明'] == name, f'第 {index} 图声明或字段不符')
        require(graph['声明种'] == kind, name + ' 图声明种与原声明不同')
        if kind == 'def':
            require(declaration['hints'] == 'abbrev' and declaration['safety'] == 'safe',
                    name + ' 本轮只核实际遇到的 abbrev/safe 定义')
            require(graph['hints'] == declaration['hints'] and graph['safety'] == declaration['safety'],
                    name + ' 定义 hints/safety 与原声明不同')
        declaration_kinds.append(kind)
        declarations.append(declaration)
        require(mapping.get('source_declaration_kind', 'thm') == kind, name + ' 映射声明种不符')
        require(mapping['source_declaration'] == declaration, name + ' 映射声明不符')
        if 'declarations' in source:
            require(source['declarations'] == [source['declaration']], name + ' 原声明列表不符')
        for field, idkey in (('expressions', 'ie'), ('names', 'in'), ('levels', 'il')):
            rows = {row[idkey]: row for row in source[field]}
            require(len(rows) == len(source[field]), name + ' 原编号重复：' + field)
            ids = mapping[field]
            require(all(type(ident) is int and ident >= 0 for ident in ids), name + ' 映射编号类型不符')
            require(len(set(ids)) == len(ids), name + ' 局部映射编号重复：' + field)
            if field != 'expressions':
                require(ids and ids[0] == 0, name + ' 名/层映射缺隐式零号')
            require(set(ids) == set(rows) | ({0} if field != 'expressions' else set()), name + ' 映射未覆盖完整原图：' + field)
            for ident, row in rows.items():
                require(ident not in unions[field] or unions[field][ident] == row, f'{field} 原编号 {ident} 合并冲突')
                unions[field][ident] = row
        def local_index(value, field, positive=False):
            require(type(value) is int and (1 if positive else 0) <= value < len(mapping[field]),
                    name + ' 局部索引越界或非整数：' + field + ' / ' + repr(value))
        local_index(graph['名号'], 'names', True)
        local_index(graph['型号'], 'expressions')
        local_index(graph[value_field], 'expressions')
        for field in ('同组', '层参', '待迁常量'):
            require(type(graph[field]) is list, name + ' 声明列表类型不符：' + field)
            for value in graph[field]:
                local_index(value, 'names', True)
        for row in graph['项表']:
            require(type(row) is list and row, name + ' 项表行类型不符')
            tag = row[0]
            if tag == '绑定':
                require(len(row) == 2 and type(row[1]) is int and row[1] >= 0, name + ' 绑定编号不符')
            elif tag == '宇宙':
                require(len(row) == 2, name + ' 宇宙行长度不符')
                local_index(row[1], 'levels')
            elif tag in ('抽象', '全称', '局部'):
                require(len(row) == (6 if tag == '局部' else 5), name + ' binder 行长度不符')
                local_index(row[1], 'names')
            elif tag == '常量':
                require(len(row) == 3 and type(row[2]) is list, name + ' 常量行结构不符')
                local_index(row[1], 'names', True)
                for value in row[2]:
                    local_index(value, 'levels')
        checks.append({'name': name, **verify_graph(graph, source, mapping)})

    def key(graph, local_name):
        return json.dumps(structural_name(graph, local_name), ensure_ascii=False, separators=(',', ':'))
    declaration_keys = [key(graph, graph['名号']) for graph in graphs]
    for name, graph in zip(names, graphs):
        actual_name = '.'.join(str(part[1]) for part in structural_name(graph, graph['名号']))
        require(actual_name == name, '声明文本名与原名字结构不同：' + name)
    require(len(set(declaration_keys)) == len(graphs) and bundle['声明名键'] == declaration_keys, '声明名键重复或不符')
    declaration_by_key = {value: index for index, value in enumerate(declaration_keys)}
    declaration_ids = {mapping['names'][graph['名号']] for graph, mapping in zip(graphs, mappings)}
    require(len(declaration_ids) == len(graphs), '声明原名字编号重复')
    ledger_rows = {row['name_id']: row for row in ledger['declarations']}
    require(len(ledger_rows) == len(ledger['declarations']), 'ledger 常量原名字编号重复')

    def parameter_records(graph_index):
        graph, mapping = graphs[graph_index], mappings[graph_index]
        return [{'local_name_index': ident, 'original_name_id': mapping['names'][ident],
                 'structural_name': structural_name(graph, ident)} for ident in graph['层参']]
    def symbolic_level(graph_index, level_index):
        graph, mapping = graphs[graph_index], mappings[graph_index]
        require(type(level_index) is int and 0 <= level_index < len(graph['层表']), '层实参索引越界')
        row = graph['层表'][level_index]
        if row == ['零层']:
            return {'kind': 'zero'}
        if row[0] == '后继层':
            require(type(row[1]) is int and 0 <= row[1] < level_index, '层后继非拓扑')
            return {'kind': 'succ', 'of': symbolic_level(graph_index, row[1])}
        if row[0] == '参数层':
            require(row[1] in graph['层参'], '参数层未在本图声明')
            return {'kind': 'param', 'original_name_id': mapping['names'][row[1]],
                    'structural_name': structural_name(graph, row[1])}
        raise ValueError('不支持的层形：' + repr(row))

    internal, external, outside, instances = [], [], [], []
    outside_seen, actual_ids, internal_ids, external_ids = set(), set(), set(), set()
    structural_by_id, id_by_structural = {}, {}
    arity_checks = 0
    for index, (graph, mapping) in enumerate(zip(graphs, mappings)):
        seen = set()
        for local_expr, row in enumerate(graph['项表']):
            if row[0] != '常量':
                continue
            local_name, levels = row[1], row[2]
            require(type(local_name) is int and 0 < local_name < len(mapping['names']), '常量名索引越界')
            ident = mapping['names'][local_name]
            name_key = key(graph, local_name)
            require(ident in ledger_rows, f'ledger 缺常量 {ident}')
            meta = ledger_rows[ident]['metadata']
            require(meta['name'] == ident, 'ledger metadata 名号不符')
            require(len(levels) == len(meta['levelParams']), f'常量 {ident} 宇宙实参数量与声明不同')
            passed = []
            for lev in levels:
                require(type(lev) is int and 0 <= lev < len(mapping['levels']), '常量层实参索引越界')
                passed.append({'local_level_index': lev, 'original_level_id': mapping['levels'][lev],
                               'symbolic': symbolic_level(index, lev)})
            arity_checks += 1
            actual_ids.add(ident)
            require(ident not in structural_by_id or structural_by_id[ident] == name_key, '同原名字编号结构不一致')
            require(name_key not in id_by_structural or id_by_structural[name_key] == ident, '同结构名具有不同原名字编号')
            structural_by_id[ident] = name_key
            id_by_structural[name_key] = ident
            if name_key in declaration_by_key:
                target = declaration_by_key[name_key]
                require(target != index, '声明直接引用自身')
                require(len(levels) == len(graphs[target]['层参']), '内部调用层参数量不符')
                require(ledger_rows[ident]['kind'] == declaration_kinds[target], '内部 ledger 声明种与目标原图不同')
                require(meta == declarations[target], '内部 ledger 声明 metadata 与目标原图不同')
                internal_ids.add(ident)
                if local_name not in seen:
                    internal.append([index, local_name, target])
                instances.append({'caller': names[index], 'caller_graph': index, 'local_expression_index': local_expr,
                                  'source_expression_id': mapping['expressions'][local_expr], 'target': names[target],
                                  'target_graph': target, 'target_original_name_id': ident,
                                  'caller_declared_parameters': parameter_records(index),
                                  'target_declared_parameters': parameter_records(target), 'passed_levels': passed,
                                  'arity_equal': True, 'universe_substitution_performed': False})
            else:
                external_ids.add(ident)
                if local_name not in seen:
                    external.append([index, local_name, name_key])
                if name_key not in outside_seen:
                    outside.append(name_key)
                    outside_seen.add(name_key)
            seen.add(local_name)
    require(bundle['内接'] == internal and bundle['外缺'] == external and bundle['外部名键'] == outside, '实际内外连接与独立重算不同')
    require(actual_ids == set(ledger_rows), 'ledger 常量 ID 全集与实际常量全集不同')
    require(internal_ids == actual_ids & declaration_ids and external_ids == actual_ids - declaration_ids, '原编号内外分类不一致')
    require(ledger['found_count'] == len(actual_ids) and ledger['missing_count'] == 0 and ledger['missing'] == [], 'ledger found/missing 计数不符')
    require(ledger['internal_count'] == len(internal_ids) and ledger['external_count'] == len(external_ids), 'ledger 内外计数不符')
    require(len(external_ids) == len(outside), '外部原名数与结构名数不同')
    for ident, row in ledger_rows.items():
        require(row['internal_this_bundle'] is (ident in internal_ids), 'ledger internal_this_bundle 分类不符')
        require(row['body_in_extracted_bundle'] is (ident in internal_ids), 'ledger body_in_extracted_bundle 分类不符')

    dependencies = {index: set() for index in range(len(graphs))}
    for caller, _, target in internal:
        dependencies[caller].add(target)
    ordered, done = [], set()
    while len(done) < len(graphs):
        previous = len(done)
        for index in range(len(graphs)):
            if index not in done and dependencies[index] <= done:
                done.add(index)
                ordered.append(index)
        require(len(done) > previous, '声明连接有循环')
    require(bundle['拓扑序'] == ordered, '依赖先出、同轮按图号扫描的拓扑序不符')
    position = {ident: index for index, ident in enumerate(ordered)}
    require(all(position[target] < position[caller] for caller, _, target in internal), '拓扑序依赖未先出')
    counts = {'unique_source_expressions': len(unions['expressions']),
              'materialized_graph_expressions': sum(len(graph['项表']) for graph in graphs),
              'internal_links': len(internal), 'external_unique_names': len(outside)}
    require(counts == expected, '实际结构计数与配置不同：' + json.dumps(counts, ensure_ascii=False))
    require(sha(binary) == sha(exe) == compiled['binary_sha256'], '运行后成品 SHA 变化')
    require(sorted(path.name for path in single.iterdir()) == [binary.name], '独件运行产生额外现场文件')
    result.update(individual_checks=checks, counts=counts, **{k: v for k, v in counts.items() if k != 'internal_links'},
                  internal_links=internal, external_reference_rows=len(external), external_references=external,
                  external_name_keys=outside, topological_order=ordered,
                  unique_source_names=len(unions['names']), unique_source_levels=len(unions['levels']),
                  ledger_found_count=len(actual_ids), ledger_internal_count=len(internal_ids),
                  ledger_external_count=len(external_ids), universe_arity_checks=arity_checks,
                  declared_universe_parameters=[{'name': name, 'parameters': parameter_records(index)} for index, name in enumerate(names)],
                  internal_constant_instances=instances, universe_substitution_performed=False,
                  compile_exit=compiled['exit_code'], compile_seconds=compiled['seconds'],
                  compile_timeout_seconds=compiled['timeout_seconds'], compiler_sha256=compiled['compiler_sha256'],
                  clang_sha256=compiled['clang_sha256'], binary_sha256=sha(exe), binary_bytes=exe.stat().st_size,
                  standalone={'cwd': '<TMP>/独件', 'env': {'PATH': '/nonexistent'}, 'members': [binary.name]},
                  structural_tests='本回单仅记录当前配置的实际复验；未运行或挪用旧结构试卷成绩')
    otool = Path('/usr/bin/otool')
    if otool.exists():
        result['dynamic_libraries'] = subprocess.check_output([str(otool), '-L', str(exe)], text=True).replace(str(out), '<TMP>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--配置', type=Path, required=True, help='JSON；其中项目文件路径均相对仓根')
    parser.add_argument('--输出', type=Path, required=True, help='新回单目录，拒绝覆盖')
    args = parser.parse_args()
    require(__debug__, '不支持 python -O：逐字段对应包含 assert')
    r = Path(__file__).resolve().parents[2]
    args.配置 = args.配置.resolve()
    out = args.输出.resolve()
    require(not out.exists(), '拒绝覆盖既有目录：' + str(out))
    out.mkdir(parents=True)
    result = {'scope': '配置所列真实证明表达的独件运行、逐字段对应与结构合订；不是完整数学核验',
              'complete_math_verified': False, 'config_sha256': sha(args.配置), 'result': '尚未完成'}
    error = None
    try:
        verify(args, r, out, result)
    except Exception as exc:
        error = exc
    for key, flag in (('sources', 'sources_unchanged'), ('correspondence_inputs', 'correspondence_inputs_unchanged')):
        if key in result:
            after = {name: sha(r / name) if (r / name).is_file() else None for name in result[key]}
            result[key + '_after'] = after
            result[flag] = after == result[key]
            if not result[flag] and error is None:
                error = ValueError(key + ' 测后发生变化')
    result['config_unchanged'] = sha(args.配置) == result['config_sha256']
    if not result['config_unchanged'] and error is None:
        error = ValueError('配置测后发生变化')
    if error is not None:
        result.update(result='复验未通过', error_type=type(error).__name__, error=str(error))
    else:
        result['result'] = '独件运行及结构对应通过；数学未核'
    write_json(out / '回单.json', result)
    print(json.dumps({key: result[key] for key in ('result', 'run_exit', 'run_seconds', 'counts', 'external_reference_rows', 'topological_order', 'complete_math_verified', 'error') if key in result}, ensure_ascii=False))
    return 1 if error is not None else 0


if __name__ == '__main__':
    sys.exit(main())
