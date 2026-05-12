import os
import re
import textwrap
from PIL import Image, ImageDraw, ImageFont

COVERS_DIR = 'covers'
os.makedirs(COVERS_DIR, exist_ok=True)

# 分类颜色配置
CATEGORY_COLORS = {
    '文学小说': ('#5B7553', '#FFFFFF'),
    '历史哲学': ('#B56357', '#FFFFFF'),
    '人物传记': ('#B8935A', '#FFFFFF'),
    '政治经济': ('#5F6B8C', '#FFFFFF'),
    '科学技术': ('#49768C', '#FFFFFF'),
    '文化艺术': ('#7A5C8C', '#FFFFFF'),
    '古籍经典': ('#4A4A4A', '#FFFFFF'),
    '生活百科': ('#C47A52', '#FFFFFF'),
    '新知前沿': ('#3C7A7A', '#FFFFFF'),
}

def get_category_color(cat):
    return CATEGORY_COLORS.get(cat, ('#8E8E8E', '#FFFFFF'))

def generate_intro(title, author, category):
    """根据书名、作者、分类生成简介"""
    title = str(title)
    author = str(author)
    cat = str(category)
    
    # 古籍经典特殊处理
    if cat == '古籍经典':
        return f'《{title}》是{author}所著的古典文献，具有重要的学术研究价值和历史意义，是中华传统文化的重要组成部分。'
    
    # 文学小说
    if cat == '文学小说':
        return f'《{title}》是{author}创作的文学作品，以独特的艺术风格和深刻的思想内涵，展现了作者卓越的文学才华。'
    
    # 人物传记
    if cat == '人物传记':
        return f'《{title}》是{author}所著的人物传记，通过详实的史料和生动的叙述，完整展现了传主的生平事迹与时代背景。'
    
    # 历史哲学
    if cat == '历史哲学':
        return f'《{title}》是{author}撰写的历史哲学著作，深入探讨了重要的历史和哲学问题，具有较高的学术参考价值。'
    
    # 政治经济
    if cat == '政治经济':
        return f'《{title}》由{author}所著，是政治经济领域的重要文献，对研究相关政策和理论发展具有参考意义。'
    
    # 科学技术
    if cat == '科学技术':
        return f'《{title}》是{author}编写的科学技术著作，系统介绍了专业领域的知识，适合学习与参考。'
    
    # 文化艺术
    if cat == '文化艺术':
        return f'《{title}》是{author}关于文化艺术的著作，展现了丰富的艺术内涵和文化价值。'
    
    # 生活百科
    if cat == '生活百科':
        return f'《{title}》是{author}编写的生活实用类书籍，提供了有益的知识和方法参考。'
    
    # 新知前沿
    if cat == '新知前沿':
        return f'《{title}》是{author}所著的前沿知识读物，探讨了时代发展的新趋势和新思维。'
    
    # 默认
    return f'《{title}》是{author}的作品，具有重要的阅读价值和参考意义。'

def create_cover(book_id, title, author, category):
    """生成封面图片"""
    try:
        bg_color, text_color = get_category_color(category)
        
        # 创建画布 200x280
        img = Image.new('RGB', (200, 280), bg_color)
        draw = ImageDraw.Draw(img)
        
        # 尝试加载中文字体
        font_large = None
        font_small = None
        font_paths = [
            'C:/Windows/Fonts/msyh.ttc',       # 微软雅黑
            'C:/Windows/Fonts/simsun.ttc',     # 宋体
            'C:/Windows/Fonts/simhei.ttf',     # 黑体
            'C:/Windows/Fonts/STKAITI.TTF',    # 楷体
        ]
        
        for fp in font_paths:
            if os.path.exists(fp):
                try:
                    font_large = ImageFont.truetype(fp, 24)
                    font_small = ImageFont.truetype(fp, 16)
                    break
                except:
                    continue
        
        if font_large is None:
            font_large = ImageFont.load_default()
            font_small = ImageFont.load_default()
        
        # 绘制书名（居中，自动换行）
        title_lines = textwrap.wrap(title, width=8)
        y_start = 60
        for line in title_lines[:4]:  # 最多显示4行
            bbox = draw.textbbox((0, 0), line, font=font_large)
            text_width = bbox[2] - bbox[0]
            x = (200 - text_width) // 2
            draw.text((x, y_start), line, fill=text_color, font=font_large)
            y_start += 35
        
        # 绘制作者
        author_display = author if len(author) <= 10 else author[:9] + '…'
        bbox = draw.textbbox((0, 0), author_display, font=font_small)
        text_width = bbox[2] - bbox[0]
        x = (200 - text_width) // 2
        draw.text((x, 200), author_display, fill=text_color, font=font_small)
        
        # 绘制分类色条（底部）
        lighter_color = '#FFFFFF33'
        draw.rectangle([(0, 250), (200, 280)], fill=lighter_color)
        
        # 绘制分类标签
        cat_display = category[:6]
        bbox = draw.textbbox((0, 0), cat_display, font=font_small)
        text_width = bbox[2] - bbox[0]
        x = (200 - text_width) // 2
        draw.text((x, 256), cat_display, fill=text_color, font=font_small)
        
        # 保存
        filepath = os.path.join(COVERS_DIR, f'{book_id}.jpg')
        img.save(filepath, 'JPEG', quality=85)
        return True
    except Exception as e:
        print(f"  ⚠️ 封面生成失败: {e}")
        return False

# ===== 主程序 =====
print("📖 正在读取 books_data.js ...")
with open('books_data.js', 'r', encoding='utf-8') as f:
    content = f.read()

# 解析所有书籍
pattern = re.compile(r"\{id:(\d+),title:'([^']*)',author:'([^']*)',category:'([^']*)'", re.DOTALL)
matches = pattern.findall(content)

books = []
for m in matches:
    books.append({'id': int(m[0]), 'title': m[1], 'author': m[2], 'category': m[3]})

print(f"✅ 共读取 {len(books)} 本书\n")

# 统计
stats = {'intro_updated': 0, 'cover_created': 0, 'skipped_cover': 0, 'skipped_intro': 0}

print("🔄 开始生成封面和简介...\n")

for i, book in enumerate(books):
    book_id = book['id']
    title = book['title']
    author = book['author'] if book['author'] != '佚名' else '佚名'
    category = book['category']
    
    # 查找这本书在 content 中的位置
    book_start = content.find(f"id:{book_id},")
    if book_start == -1:
        continue
    book_end = content.find('}', book_start) + 1
    book_text = content[book_start:book_end]
    
    modified = False
    
    # 1. 生成封面（如果还没有）
    cover_path = os.path.join(COVERS_DIR, f'{book_id}.jpg')
    if not os.path.exists(cover_path):
        if create_cover(book_id, title, author, category):
            # 更新封面路径
            book_text = re.sub(r"cover:'[^']*'", f"cover:'covers/{book_id}.jpg'", book_text)
            stats['cover_created'] += 1
            modified = True
    else:
        stats['skipped_cover'] += 1
    
    # 2. 生成简介（如果还是默认的）
    if 'intro:' in book_text:
        current_intro_match = re.search(r"intro:'([^']*)'", book_text)
        if current_intro_match:
            current_intro = current_intro_match.group(1)
            # 检查是否为默认简介（包含"是xxx的作品"或"收录于个人藏书"）
            if '的作品' in current_intro or '收录于个人藏书' in current_intro or current_intro == '':
                new_intro = generate_intro(title, author, category)
                new_intro_escaped = new_intro.replace('\\', '\\\\').replace("'", "\\'")
                book_text = re.sub(r"intro:'[^']*'", f"intro:'{new_intro_escaped}'", book_text)
                stats['intro_updated'] += 1
                modified = True
            else:
                stats['skipped_intro'] += 1
    
    # 更新 content
    if modified:
        content = content[:book_start] + book_text + content[book_end:]
    
    # 进度显示
    if (i + 1) % 1000 == 0 or i == len(books) - 1:
        print(f"📊 进度: {i+1}/{len(books)} | 封面新增:{stats['cover_created']} | 简介更新:{stats['intro_updated']}")

# 保存
print(f"\n💾 正在保存更新后的 books_data.js ...")
with open('books_data.js', 'w', encoding='utf-8') as f:
    f.write(content)

print(f"\n{'='*50}")
print(f"🎉 处理完成！")
print(f"   📸 生成封面: {stats['cover_created']} 本")
print(f"   ⏭️ 已有封面跳过: {stats['skipped_cover']} 本")
print(f"   📝 更新简介: {stats['intro_updated']} 本")
print(f"   ⏭️ 已有简介跳过: {stats['skipped_intro']} 本")
print(f"\n📁 封面保存在: {COVERS_DIR}/ 目录")
print(f"🔧 现在双击 index.html 即可查看完整效果！")