"""把已入册题目写成道码试卷；不实现 JSON 解析，不从实测答案反推预期。"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
HEADER = ['震 卷首 展',
          '家人 "json" "../../../源码/输入/严格JSON.dao"',
          '离 "解JSON" json "解JSON"']


def write(name, lines):
    source = '\n'.join(HEADER + lines + ['艮 卷终']) + '\n'
    (HERE / name).write_text(source.replace(chr(0xfeff), '\\u{feff}'), encoding='utf-8')


cases = json.loads((HERE / 'cases.json').read_text(encoding='utf-8'))
lines = []
for text, _code in cases:
    lines.extend(['召 解JSON ' + json.dumps(text, ensure_ascii=False) + ' = "回"',
                  '召 "示" 【山火贲卦】 序列化 回', '兑 示'])
write('正反例.dao', lines)

byte_cases = json.loads((HERE / '字节题目.json').read_text(encoding='utf-8'))
lines = []
for index, octets in enumerate(byte_cases):
    lines.extend([f'小畜 "字节{index}" ' + ' '.join(map(str, octets)),
                  f'召 "文" 【水雷屯卦】 字节转串 字节{index}',
                  '召 解JSON 文 = "回"', '召 "码" 【巽为风卦】 项 回 0', '兑 码'])
write('字节例.dao', lines)

text = '"' + 'a' * 65534 + '"'
write('满额.dao', ['召 解JSON ' + json.dumps(text) + ' = "回"',
                  '召 "码" 【巽为风卦】 项 回 0',
                  '召 "点" 【巽为风卦】 项 回 1',
                  '召 "串" 【巽为风卦】 项 点 1',
                  '召 "长" 【离为火卦】 字节数 串', '兑 码', '兑 长'])
print(f'JSON 题卷：{len(cases)} 个正反例、{len(byte_cases)} 个字节例、1 个满额边界')
