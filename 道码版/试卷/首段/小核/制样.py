"""只把预先列出的 47 个嵌套项写成 DaoCode；不推型、不位移、不证明。"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
cases = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
lines = ['震 卷首 展', '家人 "核" "../../../源码/核验/小核.dao"']
for entry in ('核声明', '核定理', '移位', '推型'):
    lines.append(f'离 "{entry}" 核 "{entry}"')
counter = 0


def emit(term):
    global counter
    if isinstance(term, list):
        args = ' '.join(emit(item) for item in term)
        counter += 1
        name = '项' + str(counter)
        lines.append(f'小畜 "{name}" ' + args)
        return name
    return json.dumps(term, ensure_ascii=False)


for case in cases:
    args = ' '.join(emit(arg) for arg in case['args'])
    lines.extend([f'召 {case["entry"]} {args} = "回"',
                  '召 "文" 【山火贲卦】 序列化 回', '兑 文'])
lines.append('艮 卷终')
(HERE / '小核.dao').write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(f'{len(cases)} 个小核直接题；预期仍取独立的 预期.json')
