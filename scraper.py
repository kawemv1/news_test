import aiohttp
import logging
import asyncio
import ssl
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# --- ИСТОЧНИКИ ---
SOURCES = [
    "https://digitalbusiness.kz", 
    "https://the-tech.kz",
    "https://www.spot.uz", 
    "https://limon.kg", 
    "https://bluescreen.kz",
    "https://astanahub.com/ru/community/", 
    "https://outsource.gov.uz/ru",
    "https://forbes.kz", 
    "https://kz.kursiv.media/",
    "https://weproject.media", 
    "https://asiaplustj.info", 
    "https://profit.kz"
]

# --- КОНФИГУРАЦИЯ ---
SITE_CONFIGS = {
    "digitalbusiness.kz": { "title": "div.single-title h1", "date": "div.single-date span:nth-of-type(2)", "image": "div.any_post_img img" },
    "er10.kz": { "title": "h1.elementor-heading-title", "date": "li.elementor-inline-item span.elementor-post-info__item--type-date", "image": None },
    "the-tech.kz": { "title": "h1.entry-title", "date": "time.entry-date", "image": None },
    "spot.uz": { "title": "h1.itemTitle", "date": "div.itemData span", "image": "a.lightbox-img img" },
    "limon.kg": { "title": "h1.article-title_name", "date": "time.date", "image": "a.lightview img" },
    "bluescreen.kz": { "title": "h1.article-title", "date": "time.byline-meta-date", "image": "figure.article-image img" },
    "astanahub.com": { "title": "div.text-text-strong.text-3xl", "date": "span.text-text-weak", "image": "div.aspect-[16/9] img" },
    "outsource.gov.uz": { "title": "h1", "date": None, "image": "div.aspect-[16/9] img" },
    "forbes.kz": { "title": "h1.article__title", "date": "div.article__date", "image": "picture img" },
    "kz.kursiv.media": { "title": "h1.single-header__title", "date": "time.single-publishing-time__date", "image": "a.wp-block-image img" },
    "weproject.media": { "title": "h1.infopageh1", "date": "span.infopagedatespan", "image": "div.mainarticleimgblockcontainer img" },
    "asiaplustj.info": { "title": "h1.atitle", "date": "div.article-info span", "image": "div.left-span img" },
    "profit.kz": { "title": "article.fact h1", "date": "span.published", "image": "article.fact img" }
}

# Заголовки как у настоящего браузера
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
}

async def fetch_html(session, url):
    try:
        # Отключаем проверку SSL (помогает на Mac)
        async with session.get(url, timeout=15, ssl=False) as response:
            if response.status == 200:
                # Читаем текст, игнорируя ошибки кодировки
                text = await response.text(errors='ignore')
                return text, str(response.url)
            else:
                logging.warning(f"⚠️ Статус {response.status} для {url}")
    except Exception as e:
        logging.error(f"❌ Ошибка соединения {url}: {e}")
    return None, url

async def parse_article_page(session, url):
    config = None
    for key in SITE_CONFIGS:
        if key in url:
            config = SITE_CONFIGS[key]
            break
    if not config: return None

    html, _ = await fetch_html(session, url)
    if not html: return None
    
    soup = BeautifulSoup(html, 'html.parser')
    
    try:
        title_el = soup.select_one(config['title'])
        title = title_el.get_text(strip=True) if title_el else None
        
        if not title: return None

        date_text = ""
        if config['date']:
            date_el = soup.select_one(config['date'])
            if date_el:
                date_text = date_el.get('datetime') or date_el.get_text(strip=True)
        
        img_src = None
        if config['image']:
            img_el = soup.select_one(config['image'])
            if img_el:
                img_src = img_el.get('src') or img_el.get('data-src') or img_el.get('srcset')
                if img_src and ' ' in img_src: img_src = img_src.split(' ')[0]
                if img_src and not img_src.startswith('http'): img_src = urljoin(url, img_src)

        if len(title) > 5:
            return {
                'title': title,
                'url': url,
                'date': date_text,
                'image': img_src, 
                'raw_text': title 
            }
    except Exception:
        pass
    return None

async def get_fresh_news():
    all_news = []
    
    # Создаем SSL контекст без проверки сертификата
    ssl_ctx = ssl.create_default_context()
    ssl_ctx.check_hostname = False
    ssl_ctx.verify_mode = ssl.CERT_NONE

    connector = aiohttp.TCPConnector(ssl=ssl_ctx)
    
    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        # 1. Загружаем главные страницы
        tasks = [fetch_html(session, url) for url in SOURCES]
        main_pages = await asyncio.gather(*tasks)
        
        article_urls = []
        for html, final_url in main_pages:
            if not html: continue
            
            soup = BeautifulSoup(html, 'html.parser')
            links = set()
            
            # Получаем чистый домен (например, er10.kz)
            base_domain = urlparse(final_url).netloc.replace('www.', '')
            
            for a in soup.find_all('a', href=True):
                href = a['href']
                full_url = urljoin(final_url, href)
                
                # Игнорируем внешние ссылки
                if base_domain not in full_url: continue
                
                # Фильтр для ER10
                if 'er10.kz' in base_domain:
                    if '/read/it-novosti/' not in full_url: continue
                    if '/tag/' in full_url: continue
                
                # Фильтр длины (отсекаем '/', '#', '/contacts')
                if len(href) < 10: continue

                links.add(full_url)
            
            # Берем по 3 ссылки с каждого сайта
            article_urls.extend(list(links)[:3])

        # 2. Парсим статьи
        sem = asyncio.Semaphore(10)
        async def protected_parse(url):
            async with sem:
                return await parse_article_page(session, url)

        tasks_detail = [protected_parse(url) for url in article_urls]
        results = await asyncio.gather(*tasks_detail)
        
        for res in results:
            if res: all_news.append(res)
                
    return all_news