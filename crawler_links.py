import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}


def fetch_links_vnexpress(source_url, max_links=50):
    try:
        resp = requests.get(source_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception:
        return []
    parsed = urlparse(source_url)
    base = f'{parsed.scheme}://{parsed.netloc}'
    soup = BeautifulSoup(resp.text, 'html.parser')
    results = []
    seen = set()
    # VNExpress: look for links inside h3/h2 titles or article tags
    for tag in soup.select('h3 a, h2 a, article a'):
        href = tag.get('href')
        if not href:
            continue
        full = urljoin(base, href)
        if full in seen:
            continue
        if parsed.netloc not in urlparse(full).netloc:
            continue
        title = tag.get_text(strip=True)
        if not title or len(title) < 5:
            continue
        if full.startswith('mailto:') or full.startswith('javascript:'):
            continue
        seen.add(full)
        results.append((title, full))
        if len(results) >= max_links:
            break
    return results


def fetch_links_tuoitre(source_url, max_links=50):
    try:
        resp = requests.get(source_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception:
        return []
    parsed = urlparse(source_url)
    base = f'{parsed.scheme}://{parsed.netloc}'
    soup = BeautifulSoup(resp.text, 'html.parser')
    results = []
    seen = set()
    # TuoiTre: often uses .title-news or article links
    for tag in soup.select('a'):
        href = tag.get('href')
        if not href:
            continue
        full = urljoin(base, href)
        if full in seen:
            continue
        if parsed.netloc not in urlparse(full).netloc:
            continue
        title = tag.get_text(strip=True)
        if not title or len(title) < 5:
            continue
        if any(x in full for x in ['/video', '/gallery', 'mailto:']):
            continue
        seen.add(full)
        results.append((title, full))
        if len(results) >= max_links:
            break
    return results


def fetch_links_from_source(source_url, max_links=50):
    parsed = urlparse(source_url)
    netloc = parsed.netloc.lower()
    if 'vnexpress.net' in netloc:
        return fetch_links_vnexpress(source_url, max_links=max_links)
    if 'tuoitre.vn' in netloc or 'tuoitre.com' in netloc:
        return fetch_links_tuoitre(source_url, max_links=max_links)

    # Fallback generic crawler
    try:
        resp = requests.get(source_url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
    except Exception:
        return []
    base = f'{parsed.scheme}://{parsed.netloc}'
    soup = BeautifulSoup(resp.text, 'html.parser')

    results = []
    seen = set()
    for a in soup.find_all('a'):
        href = a.get('href')
        if not href:
            continue
        full = urljoin(base, href)
        if full in seen:
            continue
        p = urlparse(full)
        if p.netloc != parsed.netloc:
            continue
        title = a.get_text(strip=True) or a.get('title')
        if not title or len(title) < 5:
            continue
        if full.startswith('mailto:') or full.startswith('javascript:') or '#' in full:
            continue
        seen.add(full)
        results.append((title, full))
        if len(results) >= max_links:
            break

    return results
