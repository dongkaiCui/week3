import pymysql
import requests
from bs4 import BeautifulSoup
import time
import re

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='qaz92451888',
    database='spider_db',
    charset='utf8'
)
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS douban_top100 (
        id INT PRIMARY KEY AUTO_INCREMENT,
        title VARCHAR(100) NOT NULL,
        rating DECIMAL(3,1) NOT NULL,
        director VARCHAR(100),
        actors VARCHAR(300),
        year INT,
        country VARCHAR(50),
        genres VARCHAR(100),
        create_time DATETIME DEFAULT CURRENT_TIMESTAMP
    )
''')

cursor.execute('TRUNCATE TABLE douban_top100')
conn.commit()

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://movie.douban.com/'
}

total = 0

for page in range(4):
    start = page * 25
    url = f'https://movie.douban.com/top250?start={start}&filter='
    resp = requests.get(url, headers=headers)
    resp.encoding = 'utf-8'
    soup = BeautifulSoup(resp.text, 'html.parser')
    items = soup.select('ol.grid_view li')
    for li in items:
        title_tag = li.select_one('.title')
        title = title_tag.text.strip() if title_tag else ''
        rating_tag = li.select_one('.rating_num')
        rating = float(rating_tag.text.strip()) if rating_tag else 0.0
        
        info_tag = li.select_one('.bd p')
        director = ''
        actors = ''
        year = 0
        country = ''
        genres = ''
        if info_tag:
            text = info_tag.get_text(strip=True)
            year_match = re.search(r'\b(\d{4})\b', text)
            if year_match:
                year = int(year_match.group(1))
            if '导演:' in text:
                director_part = text.split('导演:')[1].split(' ')[0].strip()
                director = director_part
            if '主演:' in text:
                actors_part = text.split('主演:')[1].split(' ')[0].strip()
                actors = actors_part
            if year != 0:
                year_pos = text.find(str(year))
                if year_pos != -1:
                    rest = text[year_pos + len(str(year)):].strip()
                    if '/' in rest:
                        parts = rest.split('/')
                        if len(parts) >= 2:
                            country = parts[1].strip()
                        if len(parts) >= 3:
                            genres = parts[2].strip()
        sql = '''
            INSERT INTO douban_top100 (title, rating, director, actors, year, country, genres)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        '''
        cursor.execute(sql, (title, rating, director, actors, year, country, genres))
        total += 1
    time.sleep(1)

conn.commit()
cursor.close()
conn.close()

print(f'全部完成！共入库 {total} 部电影，表名：douban_top100')