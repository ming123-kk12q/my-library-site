import pandas as pd
import json
import math

print("📖 正在读取Excel文件...")
df = pd.read_excel('书(1).xlsx', sheet_name='assetslist')
print(f"✅ 读取成功！共 {len(df)} 行\n")

def classify_book(title, author):
    t = str(title) if not isinstance(title, float) else ''
    a = str(author) if not isinstance(author, float) else ''
    c = t + a
    if any(k in c for k in ['小说','文学','诗','词','散文','童话','寓言','故事','戏曲','戏剧','随笔','杂文','日记','书信']): return '文学小说'
    if any(k in c for k in ['史','历史','哲学','思想','辩证','逻辑','伦理','美学','宗教','佛教','道教','基督','考古']): return '历史哲学'
    if any(k in c for k in ['传','评传','自传','回忆录','生平','年谱','人物','轶事','传奇']): return '人物传记'
    if any(k in c for k in ['政治','经济','法律','宪法','刑法','民法','行政','社会主义','共产','马列','马克思','列宁','毛泽东','邓小平','习近平','党','革命','改革','管理','企业','财政','金融','货币','资本','市场','贸易','统计','会计']): return '政治经济'
    if any(k in c for k in ['科学','技术','物理','化学','生物','数学','天文','地理','医学','计算机','工程','机械','电子','建筑','环境']): return '科学技术'
    if any(k in c for k in ['艺术','美术','音乐','电影','摄影','书法','绘画','文化','民俗','文物']): return '文化艺术'
    if any(k in c for k in ['生活','健康','养生','烹饪','旅游','体育','育儿','家庭','心理','人际']): return '生活百科'
    if any(k in c for k in ['互联','数字','AI','人工智能','大数据','区块链','航天','未来','趋势','前沿']): return '新知前沿'
    if any(k in c for k in ['经','典','注','疏','考','志','录','记','春秋','战国','唐','宋','元','明','清','辑','纂','钞']):
        if not any(k in c for k in ['现代','当代','计算机','网络']): return '古籍经典'
    return '历史哲学'

import re
def clean_author(a):
    if not isinstance(a, str): return '佚名'
    a = re.sub(r'[\[\(].*?[\]\)]', '', a)
    a = a.replace('著','').replace('编','').replace('撰','').replace('辑','').replace('+','').strip()
    return a if a else '佚名'

print("🔄 正在转换...")
books = []
cats = {}

for i, row in df.iterrows():
    title = str(row['正题名']) if not isinstance(row['正题名'], float) else '未知'
    author = clean_author(str(row['第一责任者']) if not isinstance(row['第一责任者'], float) else '')
    cat = classify_book(title, author)
    cats[cat] = cats.get(cat, 0) + 1
    books.append({
        'id': i+1, 'title': title, 'author': author, 'category': cat,
        'tags': [cat], 'publisher': '', 'year': '', 'pages': '',
        'intro': f'《{title}》是{author}的作品，收录于个人藏书之中。',
        'excerpt': '', 'cover': ''
    })

print("\n📊 分类统计:")
for c, n in sorted(cats.items(), key=lambda x: x[1], reverse=True):
    print(f"  {c}: {n} 本")

print(f"\n💾 正在写入 books_data.js (共{len(books)}本)...")
with open('books_data.js', 'w', encoding='utf-8') as f:
    f.write(f'// 藏书数据 共{len(books)}本\n')
    f.write('const ALL_BOOKS = [\n')
    for i, b in enumerate(books):
        t = b['title'].replace('\\','\\\\').replace("'","\\'")
        a = b['author'].replace('\\','\\\\').replace("'","\\'")
        f.write(f"    {{id:{b['id']},title:'{t}',author:'{a}',category:'{b['category']}',tags:{json.dumps(b['tags'], ensure_ascii=False)},publisher:'',year:'',pages:'',intro:'《{t}》是{a}的作品。',excerpt:'',cover:''}}")
        if i < len(books)-1: f.write(',')
        f.write('\n')
    f.write('];\n')

print(f"✅ 完成！双击 index.html 即可查看")