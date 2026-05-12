// ===== 分类系统配置 =====
const CATEGORY_CONFIG = {
    '文学小说': { color: '#5B7553', icon: '📖', label: '文学小说' },
    '历史哲学': { color: '#B56357', icon: '🏛️', label: '历史哲学' },
    '人物传记': { color: '#B8935A', icon: '👤', label: '人物传记' },
    '政治经济': { color: '#5F6B8C', icon: '⚖️', label: '政治经济' },
    '科学技术': { color: '#49768C', icon: '🔬', label: '科学技术' },
    '文化艺术': { color: '#7A5C8C', icon: '🎨', label: '文化艺术' },
    '古籍经典': { color: '#4A4A4A', icon: '📜', label: '古籍经典' },
    '生活百科': { color: '#C47A52', icon: '🏡', label: '生活百科' },
    '新知前沿': { color: '#3C7A7A', icon: '🚀', label: '新知前沿' }
};

const CATEGORY_LIST = Object.keys(CATEGORY_CONFIG);

// ALL_BOOKS 数据从 books_data.js 加载
console.log('📚 图书馆就绪：共加载 ' + ALL_BOOKS.length + ' 本书');

// ===== 工具函数 =====
function formatDate() {
    const now = new Date();
    const weekdays = ['日', '一', '二', '三', '四', '五', '六'];
    const month = now.getMonth() + 1;
    const day = now.getDate();
    const weekday = weekdays[now.getDay()];
    return {
        dateStr: month + '月' + day.toString().padStart(2, '0') + '日',
        weekday: '星期' + weekday,
        isoStr: now.getFullYear() + '-' + month.toString().padStart(2, '0') + '-' + day.toString().padStart(2, '0')
    };
}

function getCategoryColor(category) {
    return CATEGORY_CONFIG[category] ? CATEGORY_CONFIG[category].color : '#8E8E8E';
}

// ===== 推荐算法 =====
function loadHistory() {
    try {
        return JSON.parse(localStorage.getItem('recommend_history') || '[]');
    } catch(e) {
        return [];
    }
}

function saveHistory(history) {
    localStorage.setItem('recommend_history', JSON.stringify(history.slice(-300)));
}

function generateDiverseRecommendations(count) {
    count = count || 9;
    var history = loadHistory();
    var recentIds = {};
    history.forEach(function(id) { recentIds[id] = true; });
    
    // 按类别分组
    var categoryMap = {};
    ALL_BOOKS.forEach(function(book) {
        var cat = book.category || '其他';
        if (!categoryMap[cat]) categoryMap[cat] = [];
        categoryMap[cat].push(book);
    });
    
    var selected = [];
    var usedCategories = {};
    
    // 第一轮：每个类别选一本
    CATEGORY_LIST.forEach(function(cat) {
        var books = categoryMap[cat] || [];
        var available = books.filter(function(b) {
            return !recentIds[b.id] && !selected.find(function(s) { return s.id === b.id; });
        });
        if (available.length > 0) {
            var chosen = available[Math.floor(Math.random() * available.length)];
            selected.push(chosen);
            usedCategories[cat] = true;
        }
    });
    
    // 如果不够，补充
    if (selected.length < count) {
        var remaining = ALL_BOOKS.filter(function(b) {
            return !recentIds[b.id] && !selected.find(function(s) { return s.id === b.id; });
        });
        // 随机打乱
        for (var i = remaining.length - 1; i > 0; i--) {
            var j = Math.floor(Math.random() * (i + 1));
            var temp = remaining[i];
            remaining[i] = remaining[j];
            remaining[j] = temp;
        }
        remaining.forEach(function(book) {
            if (selected.length >= count) return;
            selected.push(book);
        });
    }
    
    // 随机打乱顺序
    for (var i = selected.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var temp = selected[i];
        selected[i] = selected[j];
        selected[j] = temp;
    }
    
    // 保存历史
    var newHistory = history.concat(selected.map(function(b) { return b.id; }));
    saveHistory(newHistory);
    
    // 保存今日推荐
    localStorage.setItem('today_recommend', JSON.stringify({
        date: formatDate().isoStr,
        books: selected.map(function(b) { return b.id; })
    }));
    
    return selected.slice(0, count);
}

function getTodayRecommendations() {
    var today = formatDate().isoStr;
    var cached = localStorage.getItem('today_recommend');
    if (cached) {
        try {
            var data = JSON.parse(cached);
            if (data.date === today && data.books && data.books.length > 0) {
                return data.books.map(function(id) {
                    return ALL_BOOKS.find(function(b) { return b.id === id; });
                }).filter(Boolean);
            }
        } catch(e) {}
    }
    return generateDiverseRecommendations();
}

// ===== UI 渲染 =====
function renderDateBadge() {
    var badge = document.getElementById('dateBadge');
    var d = formatDate();
    badge.innerHTML = '<span class="day">' + d.dateStr + '</span><span class="weekday">' + d.weekday + '</span><span class="label">今日推荐</span>';
}

function renderCategoryLegend() {
    var legend = document.getElementById('categoryLegend');
    legend.innerHTML = CATEGORY_LIST.map(function(cat) {
        var config = CATEGORY_CONFIG[cat];
        return '<div class="legend-item" data-category="' + cat + '" onclick="filterByCategory(\'' + cat + '\')"><span class="legend-dot" style="background:' + config.color + '"></span>' + config.icon + ' ' + cat + '</div>';
    }).join('');
}

function renderHeroCard(book) {
    var coverEl = document.getElementById('heroCover');
    if (book.cover) {
        coverEl.style.backgroundImage = 'url(' + book.cover + ')';
    } else {
        var catColor = getCategoryColor(book.category);
        coverEl.style.backgroundImage = 'linear-gradient(135deg, ' + catColor + '22, ' + catColor + '44)';
    }
    document.getElementById('heroTitle').textContent = book.title;
    document.getElementById('heroAuthor').textContent = book.author;
    var catEl = document.getElementById('heroCategory');
    catEl.textContent = book.category;
    catEl.style.background = getCategoryColor(book.category);
    document.getElementById('heroExcerpt').textContent = book.excerpt || (book.intro || '').substring(0, 50) + '...';
    document.getElementById('heroCard').setAttribute('data-book-id', book.id);
}

function renderRecommendGrid(books) {
    var grid = document.getElementById('recommendGrid');
    grid.innerHTML = books.map(function(book) {
        var catColor = getCategoryColor(book.category);
        var coverStyle = book.cover ? 'background-image:url(' + book.cover + ')' : 'background:linear-gradient(135deg,' + catColor + '22,' + catColor + '44)';
        return '<div class="book-card" data-book-id="' + book.id + '" onclick="openBookDetail(' + book.id + ')"><div class="book-cover" style="' + coverStyle + '"></div><div class="book-info"><div class="book-title">' + book.title + '</div><div class="book-author">' + book.author + '</div></div><div class="book-category-bar" style="background:' + catColor + '"></div></div>';
    }).join('');
}

function openBookDetail(bookId) {
    var book = ALL_BOOKS.find(function(b) { return b.id === bookId; });
    if (!book) return;
    
    var catColor = getCategoryColor(book.category);
    var coverEl = document.getElementById('modalCover');
    if (book.cover) {
        coverEl.style.backgroundImage = 'url(' + book.cover + ')';
    } else {
        coverEl.style.backgroundImage = 'linear-gradient(135deg,' + catColor + '22,' + catColor + '44)';
    }
    document.getElementById('modalTitle').textContent = book.title;
    document.getElementById('modalAuthor').textContent = book.author;
    
    var tags = book.tags || [book.category];
    document.getElementById('modalTags').innerHTML = tags.map(function(tag) {
        return '<span style="background:' + catColor + '">' + tag + '</span>';
    }).join('');
    
    document.getElementById('modalIntro').textContent = book.intro || '暂无简介';
    
    var meta = '';
    if (book.publisher) meta += '📖 出版社：' + book.publisher + '<br>';
    if (book.year) meta += '📅 出版年：' + book.year + '<br>';
    if (book.pages) meta += '📄 页数：' + book.pages;
    document.getElementById('modalMeta').innerHTML = meta;
    
    // 同类推荐
    var similar = ALL_BOOKS.filter(function(b) { return b.category === book.category && b.id !== book.id; });
    // 随机打乱取8本
    for (var i = similar.length - 1; i > 0; i--) {
        var j = Math.floor(Math.random() * (i + 1));
        var temp = similar[i]; similar[i] = similar[j]; similar[j] = temp;
    }
    similar = similar.slice(0, 8);
    
    document.getElementById('similarScroll').innerHTML = similar.map(function(b) {
        var c = getCategoryColor(b.category);
        var style = b.cover ? 'background-image:url(' + b.cover + ')' : 'background:linear-gradient(135deg,' + c + '22,' + c + '44)';
        return '<div class="book-card" onclick="openBookDetail(' + b.id + ')"><div class="book-cover" style="' + style + '"></div><div class="book-info"><div class="book-title">' + b.title + '</div><div class="book-author">' + b.author + '</div></div><div class="book-category-bar" style="background:' + c + '"></div></div>';
    }).join('');
    
    document.getElementById('detailModal').classList.remove('hidden');
    document.body.style.overflow = 'hidden';
}

function closeModal() {
    document.getElementById('detailModal').classList.add('hidden');
    document.body.style.overflow = '';
}

function showToast(message, duration) {
    duration = duration || 2000;
    var toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.remove('hidden');
    setTimeout(function() { toast.classList.add('hidden'); }, duration);
}

// ===== 分享 =====
function shareRecommendations(books) {
    var d = formatDate();
    var text = '📚 我的私人图书馆 · ' + d.dateStr + ' ' + d.weekday + ' 今日推荐\n\n';
    text += '🌟 今日主打：《' + (books[0] ? books[0].title : '') + '》\n\n📋 完整书单：\n';
    books.forEach(function(book, idx) {
        text += (idx + 1) + '. 《' + book.title + '》 ' + book.author + ' [' + book.category + ']\n';
    });
    text += '\n🔗 ' + window.location.href;
    
    // 微信内置浏览器不支持navigator.share，统一用复制方案
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(function() {
            showToast('📋 书单已复制！\n粘贴发送给微信好友即可');
        }).catch(function() {
            showToast('分享失败，请截图分享');
        });
    } else {
        // 降级方案：创建临时文本框
        var textarea = document.createElement('textarea');
        textarea.value = text;
        textarea.style.position = 'fixed';
        textarea.style.opacity = '0';
        document.body.appendChild(textarea);
        textarea.select();
        try {
            document.execCommand('copy');
            showToast('📋 书单已复制！\n粘贴发送给微信好友即可');
        } catch(e) {
            showToast('分享失败，请截图分享');
        }
        document.body.removeChild(textarea);
    }
}
// ===== 搜索 =====
function searchBooks(query) {
    if (!query.trim()) return [];
    var q = query.toLowerCase();
    return ALL_BOOKS.filter(function(book) {
        return book.title.toLowerCase().indexOf(q) >= 0 || book.author.toLowerCase().indexOf(q) >= 0 || book.category.toLowerCase().indexOf(q) >= 0;
    }).slice(0, 20);
}

function renderSearchResults(results) {
    var container = document.getElementById('searchResults');
    if (results.length === 0) {
        container.innerHTML = '<div class="empty-state">😔 未找到相关书籍</div>';
    } else {
        container.innerHTML = results.map(function(book) {
            var catColor = getCategoryColor(book.category);
            var coverStyle = book.cover ? 'background-image:url(' + book.cover + ')' : 'background:linear-gradient(135deg,' + catColor + '22,' + catColor + '44)';
            return '<div class="search-result-item" onclick="openBookDetail(' + book.id + ')"><div class="search-result-cover" style="' + coverStyle + '"></div><div class="search-result-info"><h4>' + book.title + '</h4><p>' + book.author + ' · ' + book.category + '</p></div></div>';
        }).join('');
    }
    container.classList.remove('hidden');
    document.getElementById('mainContent').classList.add('hidden');
}

function filterByCategory(category) {
    document.getElementById('searchInput').value = category;
    document.getElementById('searchBar').classList.remove('hidden');
    renderSearchResults(ALL_BOOKS.filter(function(b) { return b.category === category; }));
}

// ===== 初始化 =====
function init() {
    renderDateBadge();
    renderCategoryLegend();
    
    var recs = getTodayRecommendations();
    if (recs.length > 0) {
        renderHeroCard(recs[0]);
        renderRecommendGrid(recs.slice(1));
        document.getElementById('shareBtn').onclick = function() { shareRecommendations(recs); };
    }
    
    // 下拉刷新
    var startY = 0;
    document.addEventListener('touchstart', function(e) { startY = e.touches[0].pageY; }, { passive: true });
    document.addEventListener('touchend', function(e) {
        if (e.changedTouches[0].pageY - startY > 100 && window.scrollY < 10) {
            var newRecs = generateDiverseRecommendations();
            renderHeroCard(newRecs[0]);
            renderRecommendGrid(newRecs.slice(1));
            document.getElementById('shareBtn').onclick = function() { shareRecommendations(newRecs); };
            showToast('✨ 已刷新今日推荐');
        }
    });
    
    // 弹窗关闭
    document.getElementById('modalClose').onclick = closeModal;
    document.getElementById('modalBackdrop').onclick = closeModal;
    document.getElementById('heroCard').onclick = function() {
        openBookDetail(parseInt(this.getAttribute('data-book-id')));
    };
    
    // 搜索
    document.getElementById('searchBtn').onclick = function() {
        var bar = document.getElementById('searchBar');
        bar.classList.toggle('hidden');
        if (!bar.classList.contains('hidden')) {
            document.getElementById('searchInput').focus();
        } else {
            document.getElementById('searchResults').classList.add('hidden');
            document.getElementById('mainContent').classList.remove('hidden');
        }
    };
    document.getElementById('closeSearch').onclick = function() {
        document.getElementById('searchBar').classList.add('hidden');
        document.getElementById('searchResults').classList.add('hidden');
        document.getElementById('mainContent').classList.remove('hidden');
    };
    document.getElementById('searchInput').oninput = function() {
        renderSearchResults(searchBooks(this.value));
    };
}

document.addEventListener('DOMContentLoaded', init);