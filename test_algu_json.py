import json
from bs4 import BeautifulSoup
import requests

with open('algu.html', 'r', encoding='utf-8') as f:
    soup = BeautifulSoup(f.read(), 'html.parser')

scripts = soup.find_all('script', type='application/ld+json')
for s in scripts:
    data = json.loads(s.text)
    if 'CollectionPage' in data.get('@type', ''):
        items = data.get('mainEntity', {}).get('itemListElement', [])
        for item in items:
            link = item.get('url')
            name = item.get('item', {}).get('name')
            print(f"{name} -> {link}")
