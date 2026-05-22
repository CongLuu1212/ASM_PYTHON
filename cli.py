import sys
from db import init_db, list_categories, list_sources, add_source, update_source, delete_source, get_articles_page
from scheduler import fetch_links_job, fetch_contents_job, start_scheduler


def print_menu():
    print('\n=== News Aggregator CLI ===')
    print('1. Quản lý nguồn tin (Sources)')
    print('2. Xem tin tức (Articles)')
    print('3. Điều khiển Cronjob (Bật/Tắt/Chạy thủ công)')
    print('4. Khởi tạo Database (chạy SQL tạo bảng & seed)')
    print('0. Thoát')


def manage_sources():
    while True:
        print('\n-- Quản lý Sources --')
        print('1. Thêm nguồn')
        print('2. Sửa nguồn')
        print('3. Xóa nguồn')
        print('4. Xem danh sách nguồn')
        print('0. Quay lại')
        c = input('Chọn: ').strip()
        if c == '1':
            name = input('Tên nguồn: ').strip()
            url = input('URL: ').strip()
            cats = list_categories()
            print('Danh mục:')
            for cat in cats:
                print(f"{cat['id']}. {cat['name']}")
            cid = input('Chọn category_id (enter để bỏ qua): ').strip() or None
            cid = int(cid) if cid else None
            add_source(name, url, cid)
            print('Đã thêm nguồn.')
        elif c == '2':
            sources = list_sources()
            for s in sources:
                print(f"{s['id']}. {s['source_name']} - {s['url']} (cat: {s.get('category_name')})")
            sid = input('Nhập id nguồn cần sửa: ').strip()
            if not sid:
                continue
            sid = int(sid)
            name = input('Tên mới: ').strip()
            url = input('URL mới: ').strip()
            cats = list_categories()
            for cat in cats:
                print(f"{cat['id']}. {cat['name']}")
            cid = input('Chọn category_id (enter để bỏ qua): ').strip() or None
            cid = int(cid) if cid else None
            update_source(sid, name, url, cid)
            print('Đã cập nhật.')
        elif c == '3':
            sources = list_sources()
            for s in sources:
                print(f"{s['id']}. {s['source_name']} - {s['url']}")
            sid = input('Nhập id nguồn cần xóa: ').strip()
            if not sid:
                continue
            delete_source(int(sid))
            print('Đã xóa.')
        elif c == '4':
            sources = list_sources()
            for s in sources:
                print(f"{s['id']}. {s['source_name']} - {s['url']} (cat: {s.get('category_name')})")
        elif c == '0':
            break


def view_articles():
    page = 1
    per_page = 10
    while True:
        rows, total = get_articles_page(page=page, per_page=per_page)
        total_pages = (total + per_page - 1) // per_page
        print(f'-- Articles (Trang {page}/{total_pages}) - Tổng: {total} --')
        for r in rows:
            status = 'NEW' if r['status'] == 0 else 'OK'
            print(f"[{r['id']}] ({status}) {r['title']}\n  {r['url']}\n  Source: {r.get('source_name')} | Category: {r.get('category_name')} | Created: {r.get('created_at')}")
        print('\nN=Next, P=Prev, Q=Back')
        cmd = input('Chọn: ').strip().lower()
        if cmd == 'n' and page < total_pages:
            page += 1
        elif cmd == 'p' and page > 1:
            page -= 1
        elif cmd == 'q':
            break


def cron_control():
    while True:
        print('\n-- Cronjob Control --')
        print('1. Chạy lấy danh sách link (1 lần)')
        print('2. Chạy lấy nội dung chi tiết (1 lần)')
        print('3. Khởi động scheduler (vòng lặp lâu dài)')
        print('0. Quay lại')
        c = input('Chọn: ').strip()
        if c == '1':
            fetch_links_job()
            print('Hoàn tất fetch links (1 lần).')
        elif c == '2':
            fetch_contents_job()
            print('Hoàn tất fetch contents (1 lần).')
        elif c == '3':
            print('Bắt đầu scheduler (nhấn Ctrl+C để dừng)')
            start_scheduler()
        elif c == '0':
            break


def main():
    while True:
        print_menu()
        choice = input('Chọn: ').strip()
        if choice == '1':
            manage_sources()
        elif choice == '2':
            view_articles()
        elif choice == '3':
            cron_control()
        elif choice == '4':
            init_db()
            print('Database initialized (run models.sql).')
        elif choice == '0':
            print('Bye')
            sys.exit(0)


if __name__ == '__main__':
    main()
