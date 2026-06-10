import json
from bs4 import BeautifulSoup
soup = BeautifulSoup(open('algu.html', encoding='utf-8'), 'html.parser')
res = [json.loads(s.text) for s in soup.find_all('script', type='application/ld+json') if 'CollectionPage' in s.text][0]['mainEntity']['itemListElement'][0]
with open('algu_ld_test.txt', 'w', encoding='utf-8') as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
