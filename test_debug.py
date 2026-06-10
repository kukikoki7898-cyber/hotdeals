import json
data = json.load(open('hotdeals.json', encoding='utf-8'))
with open('debug_sort.txt', 'w', encoding='utf-8') as f:
    for d in data[:15]:
        f.write(f"{d['site']} | {d['time']} | {d.get('timestamp', 'none')} | {d['title']}\n")
