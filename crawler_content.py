import requests
from bs4 import BeautifulSoup

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}


def extract_vnexpress(soup):
    # VNExpress article content often in div with class 'fck_detail' or article tag
    sel = soup.select_one('div.fck_detail, div.fck_detail.clearfix, article')
    if sel:
        paragraphs = [p.get_text(strip=True) for p in sel.find_all('p') if p.get_text(strip=True)]
        if paragraphs:
            return '\n\n'.join(paragraphs)
    # fallback
    paragraphs = [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]
    return '\n\n'.join(paragraphs)


def extract_tuoitre(soup):
    # TuoiTre often uses div with class 'content fck' or 'content' inside article
    sel = soup.select_one('div.content, div.box-cat-lead, article')
    if sel:
        paragraphs = [p.get_text(strip=True) for p in sel.find_all('p') if p.get_text(strip=True)]
        if paragraphs:
            return '\n\n'.join(paragraphs)
    paragraphs = [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]
    return '\n\n'.join(paragraphs)


def extract_content_from_html(html, url=None):
    soup = BeautifulSoup(html, 'html.parser')
    domain = ''
    if url:
        from urllib.parse import urlparse
        domain = urlparse(url).netloc.lower()
    if 'vnexpress.net' in domain:
        return extract_vnexpress(soup)
    if 'tuoitre.vn' in domain or 'tuoitre.com' in domain:
        return extract_tuoitre(soup)

    # Generic fallback: main/article or largest div
    article = soup.find('article')
    if article:
        text = '\n\n'.join(p.get_text(strip=True) for p in article.find_all('p') if p.get_text(strip=True))
        if text:
            return text

    main = soup.find('main')
    if main:
        text = '\n\n'.join(p.get_text(strip=True) for p in main.find_all('p') if p.get_text(strip=True))
        if text:
            return text

    divs = soup.find_all('div')
    best = ''
    for d in divs:
        t = ' '.join(p.get_text(strip=True) for p in d.find_all('p'))
        if len(t) > len(best):
            best = t
    if best:
        return best

    paragraphs = [p.get_text(strip=True) for p in soup.find_all('p') if p.get_text(strip=True)]
    return '\n\n'.join(paragraphs)


def fetch_article(url):
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception:
        return None, None

    content = extract_content_from_html(resp.text, url=url)
    summary = ''
    if content:
        summary = content.split('\n\n')[0][:500]
    return summary, content
