import pymysql
import matplotlib
matplotlib.use('Agg')  
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='qaz92451888',
    database='spider_db',
    charset='utf8'
)
cursor = conn.cursor()

cursor.execute('SELECT title, rating FROM douban_top100 ORDER BY rating DESC')
movies = cursor.fetchall()
cursor.close()
conn.close()

titles = [row[0] for row in movies]
ratings = [row[1] for row in movies]

fig, ax = plt.subplots(figsize=(40, 100))  
bars = ax.barh(titles, ratings, color='skyblue', height=0.6)
ax.set_xlabel('评分')
ax.set_title('豆瓣Top100 全部电影评分排序（精确数值）')
ax.invert_yaxis()

for bar, rating in zip(bars, ratings):
    ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
            f'{rating:.1f}', va='center', ha='left', fontsize=8)

plt.tight_layout()
plt.savefig('douban_top100_chart.png', dpi=150)  
print('图表已保存为 douban_top100_chart.png')