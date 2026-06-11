import requests
from bs4 import BeautifulSoup
import json
import time
import urllib.parse
from datetime import datetime, timezone, timedelta

# 한국 시간대(KST) 설정
KST = timezone(timedelta(hours=9))

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'ko-KR,ko;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Connection': 'keep-alive',
}

def parse_to_timestamp(time_str):
    now = datetime.now(KST)
    ts = str(time_str).strip()
    
    if 'T' in ts:
        try:
            return datetime.fromisoformat(ts.replace('Z', '+00:00')).timestamp()
        except:
            pass
            
    if ':' in ts and '-' not in ts:
        parts = ts.split(':')
        try:
            if len(parts) == 3:
                return now.replace(hour=int(parts[0]), minute=int(parts[1]), second=int(parts[2]), microsecond=0).timestamp()
            elif len(parts) == 2:
                return now.replace(hour=int(parts[0]), minute=int(parts[1]), second=0, microsecond=0).timestamp()
        except:
            pass
            
    if '/' in ts or '.' in ts:
        clean = ts.replace('/', '.').split('.')
        try:
            if len(clean) >= 3:
                y = int(clean[0])
                m = int(clean[1])
                d = int(clean[2])
                if y < 100: y += 2000
                return datetime(y, m, d, tzinfo=KST).timestamp()
        except:
            pass
            
    return now.timestamp()

def crawl_eomisae():
    """어미새 크롤링: JSON-LD 구조 및 Fallback HTML 파싱"""
    url = "https://eomisae.co.kr/os"
    results = []
    try:
        response = requests.get(url, headers=HEADERS)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 이미지 및 시간 매핑 (HTML에서 먼저 추출)
        image_map = {}
        time_map = {}
        cards = soup.select('.card_el')
        for card in cards:
            a_tag = card.select_one('h3 a')
            img_tag = card.select_one('img.tmb') or card.select_one('.tmb_wrp img')
            time_tag = card.select_one('.card_content p span:nth-of-type(2)')
            if a_tag:
                link = a_tag.get('href', '')
                if not link.startswith('http'):
                    link = 'https://eomisae.co.kr' + link
                if img_tag:
                    src = img_tag.get('src', '')
                    if not src.startswith('http'):
                        src = 'https://eomisae.co.kr' + src
                    image_map[link] = src
                if time_tag:
                    time_map[link] = time_tag.text.strip()

        # 1. JSON-LD 파싱 (가장 안정적)
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            if 'CollectionPage' in script.text and 'ItemList' in script.text:
                data = json.loads(script.text)
                items = data.get('mainEntity', {}).get('itemListElement', [])
                for item in items:
                    article = item.get('item', {})
                    title = article.get('headline')
                    link = article.get('url')
                    if title and link:
                        if not link.startswith('http'):
                            link = 'https://eomisae.co.kr' + link
                        uid = link.split('/')[-1]
                        
                        # 광고성 게시물 필터링
                        if 'adlink' not in link and title != 'list_adsense':
                            time_str = time_map.get(link, '최근')
                            results.append({
                                'site': '어미새',
                                'title': title,
                                'url': link,
                                'image': image_map.get(link, ''),
                                'time': time_str,
                                'timestamp': parse_to_timestamp(time_str),
                                'id': f"eomi_{uid}"
                            })
                break
        
        # 2. Fallback: HTML 구조 파싱
        if not results:
            cards = soup.select('.card_el')
            for card in cards:
                title_tag = card.select_one('h3 a')
                time_tag = card.select_one('.card_content p span:nth-of-type(2)')
                if title_tag:
                    title = title_tag.text.strip()
                    link = title_tag.get('href', '')
                    if not link.startswith('http'):
                        link = 'https://eomisae.co.kr' + link
                    time_str = time_tag.text.strip() if time_tag else '최근'
                    uid = link.split('/')[-1]
                    if 'adlink' not in link:
                        results.append({
                            'site': '어미새',
                            'title': title,
                            'url': link,
                            'image': image_map.get(link, ''),
                            'time': time_str,
                            'timestamp': parse_to_timestamp(time_str),
                            'id': f"eomi_{uid}"
                        })
    except Exception as e:
        print(f"[어미새] 크롤링 에러: {e}")
    return results

def crawl_ppomppu():
    """뽐뿌 크롤링: euc-kr 인코딩 처리 및 테이블 파싱"""
    url = "https://www.ppomppu.co.kr/zboard/zboard.php?id=ppomppu"
    results = []
    try:
        response = requests.get(url, headers=HEADERS)
        response.encoding = 'euc-kr' # 한글 깨짐 방지
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        rows = soup.select('tr.baseList, tr.list1, tr.list0')
        for row in rows:
            # 뽐뿌 최신 구조 반영
            title_tag = row.select_one('a.baseList-title span, a.baseList-title font, font.list_title')
            if not title_tag:
                # 폰트가 없으면 a 태그 내부 텍스트 탐색
                title_tag = row.select_one('a.baseList-title')
                if not title_tag:
                    a_tags = row.select('a')
                    for a in a_tags:
                        if 'view.php' in a.get('href', ''):
                            title_tag = a
                            break
                        
            link_tag = row.select_one('a.baseList-title') or title_tag
            if title_tag and link_tag:
                title = title_tag.text.strip()
                # 불필요한 머리말 텍스트 정리 (예: [종료])
                title = title.replace('[종료]', '').strip()
                href = link_tag.get('href', '')
                if not href or 'view.php' not in href:
                    continue
                
                link = f"https://www.ppomppu.co.kr/zboard/{href}"
                
                # 등록 시간 추출
                time_tag = row.select_one('time.baseList-time')
                tds = row.select('td.eng.list_vspace')
                if time_tag:
                    time_str = time_tag.text.strip()
                elif tds:
                    time_str = tds[0].text.strip()
                else:
                    time_str = '최근'
                
                # 고유 ID 추출
                parsed = urllib.parse.urlparse(link)
                qs = urllib.parse.parse_qs(parsed.query)
                uid = qs.get('no', [''])[0]
                
                # 이미지 추출
                img_tag = row.select_one('a.baseList-thumb img')
                image = img_tag.get('src', '') if img_tag else ''
                if image.startswith('//'):
                    image = 'https:' + image
                elif image.startswith('/'):
                    image = 'https://www.ppomppu.co.kr' + image
                
                if uid:
                    results.append({
                        'site': '뽐뿌',
                        'title': title,
                        'url': link,
                        'image': image,
                        'time': time_str,
                        'timestamp': parse_to_timestamp(time_str),
                        'id': f"ppom_{uid}"
                    })
    except Exception as e:
        print(f"[뽐뿌] 크롤링 에러: {e}")
    return results

def crawl_algumon():
    """알구몬 크롤링: JSON-LD 구조 및 Fallback HTML 파싱"""
    url = "https://algumon.com/n/deal"
    results = []
    try:
        response = requests.get(url, headers=HEADERS)
        response.encoding = 'utf-8' # 알구몬 서버 인코딩(ISO-8859-1) 자동감지 오류 수정
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 가격 매핑 (HTML에서 추출)
        price_map = {}
        price_nodes = soup.select('.deal-price-text')
        for node in price_nodes:
            # 상위 요소 중 링크를 포함하는 컨테이너 찾기
            parent = node.parent
            for _ in range(5):
                if parent:
                    a_tag = parent.select_one('a[href^="/deal/"]')
                    if a_tag:
                        href = a_tag.get('href', '')
                        link = f"https://algumon.com{href}"
                        price_map[link] = node.text.strip()
                        break
                    parent = parent.parent

        # 1. JSON-LD 파싱 (가장 안정적)
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            data = json.loads(script.text)
            if data.get('@type') == 'CollectionPage':
                items = data.get('mainEntity', {}).get('itemListElement', [])
                for item in items:
                    link = item.get('url', '')
                    item_data = item.get('item', {})
                    name = item_data.get('name', '')
                    image = item_data.get('image', '')
                    
                    if link and name:
                        uid = link.split('/')[-1]
                        
                        # 가격 정보가 있으면 제목 앞에 추가
                        price = price_map.get(link)
                        if price:
                            name = f"[{price}] {name}"
                            
                        # 시간 계산
                        date_created = item_data.get('dateCreated', '')
                        ts = parse_to_timestamp(date_created)
                        diff = time.time() - ts
                        if diff < 3600:
                            time_str = f"{int(diff/60)}분 전"
                        elif diff < 86400:
                            time_str = f"{int(diff/3600)}시간 전"
                        else:
                            time_str = datetime.fromtimestamp(ts, tz=KST).strftime('%y.%m.%d')
                            
                        results.append({
                            'site': '알구몬',
                            'title': name,
                            'url': link,
                            'image': image,
                            'time': time_str,
                            'timestamp': ts,
                            'id': f"algu_{uid}"
                        })
                break
                
        # 2. Fallback: HTML a 태그 파싱
        if not results:
            items = soup.select('a[href^="/deal/"]')
            for item in items:
                title = item.text.strip()
                if not title:
                    continue
                    
                link = f"https://algumon.com{item['href']}"
                uid = link.split('/')[-1]
                
                # 중복 방지를 위한 간단한 검사
                if not any(r['id'] == f"algu_{uid}" for r in results):
                    results.append({
                        'site': '알구몬',
                        'title': title,
                        'url': link,
                        'image': '',
                        'time': '최근',
                        'timestamp': parse_to_timestamp(''),
                        'id': f"algu_{uid}"
                    })
    except Exception as e:
        print(f"[알구몬] 크롤링 에러: {e}")
    return results

def main():
    print("핫딜 데이터 수집 시작...")
    
    print("- 어미새 크롤링 중...")
    eomi_deals = crawl_eomisae()
    
    print("- 뽐뿌 크롤링 중...")
    ppom_deals = crawl_ppomppu()
    
    print("- 알구몬 크롤링 중...")
    algu_deals = crawl_algumon()
    
    deals = eomi_deals + ppom_deals + algu_deals
    
    # 시간순 정렬 (최신글이 맨 위로)
    deals.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
    
    # 중복 제거 (id 기준, 순서 유지)
    seen = set()
    final_deals = []
    for deal in deals:
        if deal['id'] not in seen:
            seen.add(deal['id'])
            # 프론트엔드 전송 전 timestamp 필드 제거(옵션)
            deal.pop('timestamp', None)
            final_deals.append(deal)
    
    # 출력 파일 저장
    output_file = 'hotdeals.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_deals, f, ensure_ascii=False, indent=2)
        
    print(f"수집 완료: 총 {len(final_deals)}개의 핫딜이 {output_file}에 저장되었습니다.")
    print("이제 로컬 서버를 실행하여 index.html을 확인하세요. (예: python -m http.server 8000)")

if __name__ == "__main__":
    main()
