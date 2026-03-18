import re
from collections import Counter
import pandas as pd

# Слова, які ми ігноруємо
IGNORED_WORDS = {
    'і', 'в', 'на', 'з', 'що', 'до', 'як', 'за', 'та', 'про', 'це', 'від', 
    'але', 'чи', 'й', 'у', 'щоб', 'для', 'а', 'не', 'по', 'під', 'над', 
    'через', 'при', 'після', 'вже', 'буде', 'був', 'була', 'були', 'його', 
    'її', 'їх', 'він', 'вона', 'вони', 'ми', 'ви', 'я', 'ти', 'який', 
    'яка', 'яке', 'відео', 'які', 'новини', 'тсн', 'укрінформ', 'правда', 'року', 'років', 'фото', 'проти'
}

# Очищення тексту від зайвих символів
def process_text(text):
    text = text.lower()
    words_only = re.findall(r'\b[а-яіїєґ]+\b', text)
    return [word for word in words_only if word not in IGNORED_WORDS and len(word) > 2]

# Визначення часу доби
def get_day_part(hour):
    if hour < 12: return 'Ранок'
    elif hour < 18: return 'День'
    else: return 'Вечір'

# Пошук часу публікації новини
def find_news_hour(html_node):
    time_node = html_node.find(['time', 'span', 'div'])
    if time_node:
        found = re.search(r'\b([0-2]?[0-9]):[0-5][0-9]\b', time_node.text)
        if found: return int(found.group(1))
        
    found = re.search(r'\b([0-2]?[0-9]):[0-5][0-9]\b', html_node.text)
    if found: return int(found.group(1))
    return None

# Витягування даних з HTML сторінки
def parse_news_blocks(soup, date_obj):
    extracted_data = []
    seen_news = set()
    news_blocks = soup.find_all(['div', 'article'])
    
    for block in news_blocks:
        link_tag = block.find('a')
        if not link_tag: continue
        
        text = link_tag.text.strip()
        # Перевірка довжини заголовка
        if 30 < len(text) < 250:
            short_id = text[:30]
            if short_id in seen_news: continue
            seen_news.add(short_id)
            
            words = process_text(text)
            if words:
                hour = find_news_hour(block)
                if hour is not None:
                    extracted_data.append({
                        'дата': date_obj.strftime('%d.%m.%Y'),
                        'час': get_day_part(hour),
                        'tokens': words
                    })
    return extracted_data

# Створення фінальної таблиці з топ-5 словами
def create_dataframe(data_list):
    if not data_list: return pd.DataFrame()
    
    df_temp = pd.DataFrame(data_list)
    rows = []
    
    # Групуємо за датою та часом доби
    for (d, t), group in df_temp.groupby(['дата', 'час']):
        all_words = []
        for token_list in group['tokens']:
            all_words.extend(token_list)
            
        top5 = Counter(all_words).most_common(5)
        if top5:
            words = [item[0] for item in top5]
            counts = [item[1] for item in top5]
            
            rows.append({
                'дата': d,
                'час': t,
                'топ-5 термінів': ", ".join(words),
                'частота топ-5 тремінів': ", ".join(map(str, counts)),
                'сума топ-5 термінів': sum(counts)
            })
            
    result_df = pd.DataFrame(rows)
    
    # Сортування за часом
    if not result_df.empty:
        sort_order = {'Ранок': 1, 'День': 2, 'Вечір': 3}
        result_df['temp_sort'] = result_df['час'].map(sort_order)
        result_df['date_sort'] = pd.to_datetime(result_df['дата'], format='%d.%m.%Y')
        result_df = result_df.sort_values(['date_sort', 'temp_sort']).drop(columns=['temp_sort', 'date_sort'])
        
    return result_df