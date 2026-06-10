import requests
from bs4 import BeautifulSoup
res = requests.get('https://algumon.com/n/deal', headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})
with open('algu.html', 'w', encoding='utf-8') as f:
    f.write(res.text)
