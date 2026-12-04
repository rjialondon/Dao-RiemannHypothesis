"""只制写47题；两份资源形状用DAO循环构造，不推型、不位移、不证明。"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
cases = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
lines = ['震 卷首 展', '家人 "核" "../../../源码/核验/小核.dao"']
for entry in ('核声明', '核定理', '移位', '推型'):
    lines.append(f'离 "{entry}" 核 "{entry}"')
counter = 0


def list_count(term):
    return 1 + sum(list_count(x) for x in term) if isinstance(term, list) else 0


def emit(term):
    global counter
    if isinstance(term, list):
        args = ' '.join(emit(item) for item in term)
        counter += 1
        name = '项' + str(counter)
        lines.append(f'小畜 "{name}" ' + args)
        return name
    return json.dumps(term, ensure_ascii=False)


def compact(term, topology, layers):
    """构造同一测试数据；先与独立保留的完整cases逐值相等检查。"""
    global counter
    expected = ['sort', 0]
    for _ in range(layers):
        expected = ['pi', ['sort', 0] if topology == 'chain' else expected, expected]
    if term != expected:
        raise ValueError('资源题完整输入已改变，不可沿用旧构造')
    # 仍保留原来静态展开后的最终编号，使其余45题源码保持原样。
    counter += list_count(term)
    name = '项' + str(counter)
    fresh = '资源新' + str(counter)
    domain = '资源域' + str(counter)
    lines.append(f'小畜 "{name}" "sort" 0')
    lines.append(f'小畜 "{fresh}"')
    if topology == 'chain':
        lines.append(f'小畜 "{domain}" "sort" 0')
    else:
        domain = name
    lines.extend([f'复 {layers} {{',
                  f'    清空 "{fresh}"',
                  f'    小畜 "{fresh}" "pi" {domain} {name}',
                  f'    乾 "{name}" {fresh}', '}'])
    return name


for case in cases:
    args = []
    for position, arg in enumerate(case['args']):
        if case['name'] == 'depth-incomplete' and position == 1:
            args.append(compact(arg, 'chain', 33))
        elif case['name'] == 'total-nodes-incomplete':
            args.append(compact(arg, 'binary', 11))
        else:
            args.append(emit(arg))
    lines.extend([f'召 {case["entry"]} {" ".join(args)} = "回"',
                  '召 "文" 【山火贲卦】 序列化 回', '兑 文'])
lines.append('艮 卷终')
(HERE / '小核.dao').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f'{len(cases)} 个小核直接题；预期仍取独立的 预期.json')
