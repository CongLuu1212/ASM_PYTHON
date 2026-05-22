import schedule
import time
from db import list_sources, insert_article_if_not_exists, get_pending_articles, update_article_content
from crawler_links import fetch_links_from_source
from crawler_content import fetch_article


def fetch_links_job():
    print('[scheduler] Running fetch_links_job')
    sources = list_sources()
    for s in sources:
        url = s.get('url')
        sid = s.get('id')
        cid = s.get('category_id')
        links = fetch_links_from_source(url, max_links=100)
        for title, link in links:
            insert_article_if_not_exists(sid, cid, title, link)


def fetch_contents_job():
    print('[scheduler] Running fetch_contents_job')
    pending = get_pending_articles(limit=200)
    for a in pending:
        aid = a['id']
        url = a['url']
        summary, content = fetch_article(url)
        if content:
            update_article_content(aid, summary, content)


def start_scheduler():
    # Cronjob 1: every day at 08:00
    schedule.every().day.at('08:00').do(fetch_links_job)
    # Cronjob 2: every 30 minutes
    schedule.every(30).minutes.do(fetch_contents_job)

    print('Scheduler started. Press Ctrl+C to stop.')
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print('Scheduler stopped')
