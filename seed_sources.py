from db import list_sources, add_source

DEFAULT_SOURCES = [
    {'source_name': 'VnExpress', 'url': 'https://vnexpress.net/'},
    {'source_name': 'Tuoi Tre', 'url': 'https://tuoitre.vn/'}
]


def seed():
    exist = list_sources()
    exist_urls = {s['url'] for s in exist}
    for s in DEFAULT_SOURCES:
        if s['url'] in exist_urls:
            print('Exists:', s['url'])
            continue
        add_source(s['source_name'], s['url'], None)
        print('Inserted:', s['url'])


if __name__ == '__main__':
    seed()
