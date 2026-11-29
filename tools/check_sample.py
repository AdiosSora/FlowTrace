from pathlib import Path
import json, sys, re
R = Path(__file__).resolve().parents[1]
st = json.loads((R/'samples/FlowTrace_サンプル_植物の観察記録.json').read_text(encoding='utf-8'))
safe = re.compile(r'^[a-zA-Z0-9_-]{1,128}$')
ids = set(); problems = []
def ID(v, where):
    if not isinstance(v, str) or not safe.match(v) or v in ids: problems.append((where, v))
    ids.add(v)
ss = st['scenarios']
for s in ss:
    ID(s.get('id'), 'scenario')
    def walk(arr, level, path):
        nums = set()
        for n in arr:
            ID(n.get('id'), f'L{level} {path}')
            k = n.get('n')
            if not isinstance(k, int) or k < 1 or k in nums or not str(n.get('name', '')).strip(): problems.append(('n/name', level, n.get('name'), k))
            nums.add(k)
            if level < 3: walk(n.get('children', []), level + 1, path + '/' + str(n.get('name')))
            else:
                if not isinstance(n.get('expected'), list): problems.append(('expected', n.get('name')))
                if not isinstance(n.get('serial'), int): problems.append(('serial', n.get('name'), n.get('serial')))
    walk(s['actors'], 0, '')
print('scenarios', len(ss), 'problems', problems[:10], 'trash' , type(st.get('trash17')).__name__)
