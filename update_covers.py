import os
import re

COVERS_DIR = 'covers'

print("🔄 正在更新封面路径...")

# 读取 books_data.js
with open('books_data.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 获取所有已有的封面文件
existing_covers = set()
if os.path.exists(COVERS_DIR):
    for filename in os.listdir(COVERS_DIR):
        if filename.endswith('.jpg'):
            book_id = filename.replace('.jpg', '')
            existing_covers.add(book_id)

print(f"📸 已获取封面: {len(existing_covers)} 本")

# 更新 cover 字段
def update_cover(match):
    """替换每本书的 cover 字段"""
    book_text = match.group(0)
    # 提取 book id
    id_match = re.search(r"id:\s*(\d+)", book_text)
    if id_match:
        book_id = id_match.group(1)
        if book_id in existing_covers:
            cover_url = f'covers/{book_id}.jpg'
            # 替换 cover 字段
            book_text = re.sub(r"cover:\s*'[^']*'", f"cover: '{cover_url}'", book_text)
    return book_text

# 匹配每本书的对象
book_pattern = re.compile(r'\{\s*id:\s*\d+.*?\}', re.DOTALL)
updated_content = book_pattern.sub(update_cover, content)

# 写入更新后的文件
with open('books_data.js', 'w', encoding='utf-8') as f:
    f.write(updated_content)

# 统计更新数量
updated_count = len(re.findall(r"cover:\s*'covers/\d+\.jpg'", updated_content))
print(f"✅ 已更新 {updated_count} 本书的封面路径")
print(f"📊 仍有 {len(existing_covers) - updated_count} 个封面文件未匹配到书籍")