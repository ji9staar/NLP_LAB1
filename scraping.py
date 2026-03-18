import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta

DAYS_TO_SCRAPE = 7

# Завантаження HTML коду сторінки
def get_html(url):
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            return BeautifulSoup(response.text, 'lxml')
    except Exception as error:
        print(f"Помилка доступу до {url}: {error}")
    return None

# Створення списку посилань на новини за останні дні
def generate_urls(days_count):
    urls_dict = {}
    current_date = datetime.now()
    
    for i in range(1, days_count + 1):
        target_date = current_date - timedelta(days=i)
        
        # Формати дат для різних сайтів
        pravda_date = target_date.strftime('%d%m%Y')
        korr_date = target_date.strftime('%Y-%m-%d')
        
        links = [
            f"https://www.pravda.com.ua/archives/date_{pravda_date}/",
            f"https://ua.korrespondent.net/all/{korr_date}/"
        ]
        urls_dict[target_date] = links
        
    return urls_dict