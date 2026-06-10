import json
from bs4 import BeautifulSoup
soup = BeautifulSoup(open('algu.html', encoding='utf-8'), 'html.parser')
res = [t.text.strip() for t in soup.select('.deal-price-text')]
with open('algu_deals_json.txt', 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
