import re
html = open('algu.html', encoding='utf-8').read()
matches = re.findall(r'.{0,30}249,240.{0,30}', html)
with open('algu_price_test.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(matches))
