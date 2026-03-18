import pandas as pd
import matplotlib.pyplot as plt
from wordcloud import WordCloud

# Імпортуємо наші власні модулі
from scraping import generate_urls, get_html, DAYS_TO_SCRAPE
from parsing import parse_news_blocks, create_dataframe
from trends import run_trends_analysis

RESULT_FILE = "lab_output.csv"

# Генерація хмари слів
def create_wordcloud(df):
    word_counts = {}
    for _, row in df.iterrows():
        words = [w.strip() for w in row['топ-5 термінів'].split(',')]
        counts = [int(c.strip()) for c in str(row['частота топ-5 тремінів']).split(',')]
        
        for w, c in zip(words, counts):
            word_counts[w] = word_counts.get(w, 0) + c
            
    wc = WordCloud(width=800, height=400, background_color='white').generate_from_frequencies(word_counts)
    plt.figure(figsize=(10, 5))
    plt.imshow(wc, interpolation='bilinear')
    plt.axis('off')
    plt.title('Найпопулярніші слова в новинах')
    plt.savefig('wordcloud_result.png')
    plt.close()

if __name__ == '__main__':
    print("Збір даних")
    urls_dict = generate_urls(DAYS_TO_SCRAPE)
    all_news_records = []
    
    for date, urls in urls_dict.items():
        print(f"Обробка дати: {date.strftime('%Y-%m-%d')}")
        for u in urls:
            soup = get_html(u)
            if soup:
                records = parse_news_blocks(soup, date)
                all_news_records.extend(records)
    
    print("Формування таблиці")
    final_df = create_dataframe(all_news_records)
    
    if not final_df.empty:
        final_df.to_csv(RESULT_FILE, index=False, encoding='utf-8-sig')
        print(f"Дані збережено у файл {RESULT_FILE}")
        
        print("Створення хмари слів")
        create_wordcloud(final_df)
        
        print("Аналіз трендів")
        run_trends_analysis(final_df)
        
        print("Файли збережені")
    else:
        print("Не вдалося зібрати дані.")