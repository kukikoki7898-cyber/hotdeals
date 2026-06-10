from bs4 import BeautifulSoup
soup = BeautifulSoup(open('algu.html', encoding='utf-8'), 'html.parser')
with open('algu_deals.txt', 'w', encoding='utf-8') as f:
    for a in soup.select('a[href^="/deal/"]'):
        parent = a.parent.parent.parent
        f.write(parent.text.strip().replace('\n', ' ') + '\n')
