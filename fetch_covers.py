import requests
import time
import os
import re
from urllib.parse import quote
from PIL import Image
from io import BytesIO

COVERS_DIR = 'covers'
os.makedirs(COVERS_DIR, exist_ok=True)

# 读取数据
with open('books_data.js', 'r', encoding='utf-8') as f:
    content = f.read()

pattern = re.compile(r"id:(\d+),title:'([^']*)',author:'([^']*)'")
matches = pattern.findall(content)
books = [{'id': int(m[0]), 'title': m[1], 'author': m[2]} for m in matches]

# 只处理前20本（先快速测试）
books = books[:20]
print(f'测试模式：处理前 {len(books)} 本书\n')

success = 0
fail = 0

for i, book in enumerate(books):
    bid = book['id']
    title = book['title']
    author = book['author'] if book['author'] != '佚名' else ''
    
    # 已有封面就跳过
    if os.path.exists(os.path.join(COVERS_DIR, f'{bid}.jpg')):
        success += 1
        print(f'  [{i+1}/{len(books)}] 跳过 {title[:20]}... (已有)')
        continue
    
    cover_url = None
    
    # 豆瓣
    try:
        q = f'{title} {author}'.strip()
        url = f'https://book.douban.com/subject_search?search_text={quote(q)}'
        headers = {'User-Agent': 'Mozilla/5.0'}
        resp = requests.get(url, headers=headers, timeout=10)
        pics = re.findall(r'https?://img\d+\.doubanio\.com/view/subject/[ms]/public/s\d+\.jpg', resp.text)
        if pics:
            cover_url = pics[0].replace('/s/', '/m/')
            time.sleep(1)
    except Exception as e:
        pass
    
    # 下载
    if cover_url:
        try:
            img_resp = requests.get(cover_url, headers=headers, timeout=10)
            if img_resp.status_code == 200 and len(img_resp.content) > 2000:
                img = Image.open(BytesIO(img_resp.content))
                if img.mode in ('RGBA', 'P'):
                    img = img.convert('RGB')
                img.thumbnail((200, 280), Image.LANCZOS)
                canvas = Image.new('RGB', (200, 280), (245, 243, 238))
                canvas.paste(img, ((200 - img.size[0]) // 2, (280 - img.size[1]) // 2))
                canvas.save(os.path.join(COVERS_DIR, f'{bid}.jpg'), 'JPEG', quality=85)
                success += 1
                print(f'  [{i+1}/{len(books)}] 成功 {title[:20]}...')
            else:
                fail += 1
                print(f'  [{i+1}/{len(books)}] 失败 {title[:20]}...')
        except Exception as e:
            fail += 1
            print(f'  [{i+1}/{len(books)}] 错误 {title[:20]}...')
    else:
        fail += 1
        print(f'  [{i+1}/{len(books)}] 无图 {title[:20]}...')
    
    time.sleep(2)

print(f'\n完成！成功:{success} 失败:{fail}')