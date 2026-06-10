import json
from bs4 import BeautifulSoup
soup = BeautifulSoup(open('algu.html', encoding='utf-8'), 'html.parser')
res = [t.text.strip() for t in soup.find_all(string=True) if '전' in t.text.strip() and len(t.text.strip()) < 10]
with open('algu_time.txt', 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
