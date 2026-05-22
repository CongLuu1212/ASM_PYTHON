from db import get_articles_page, get_pending_articles

def main():
    rows, total = get_articles_page(1, 10)
    pending = get_pending_articles(limit=1000)
    print('Total articles in DB:', total)
    print('Pending (status=0):', len(pending))
    for r in rows[:5]:
        title = r['title'] or ''
        print('-', r['id'], title[:120])

if __name__ == '__main__':
    main()
