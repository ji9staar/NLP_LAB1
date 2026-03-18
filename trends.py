import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import datetime

plt.style.use('ggplot') 
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.size'] = 11

# Побудова графіка прогнозу на 7 днів
def make_prediction_plot(dates, values, plot_title, file_out):
    x_data = np.arange(len(values)).reshape(-1, 1)
    y_data = np.array(values)
    
    # Створюємо та навчаємо модель
    model = LinearRegression()
    model.fit(x_data, y_data)
    
    y_pred = model.predict(x_data)
    
    # Робимо прогноз на майбутнє
    x_future = np.arange(len(values), len(values) + 7).reshape(-1, 1)
    y_future = model.predict(x_future)
    future_dates = [dates.iloc[-1] + datetime.timedelta(days=i) for i in range(1, 8)]
    
    plt.figure(figsize=(10, 6)) 
    plt.plot(dates, y_data, marker='D', color='#8A2BE2', linewidth=2, label='Фактичні показники') 
    plt.plot(dates, y_pred, linestyle='-.', color='#FF8C00', linewidth=2, label='Лінія тренду') 
    plt.plot(future_dates, y_future, marker='^', markersize=8, color='#00CED1', linewidth=2, label='Прогноз (7 днів)') 
    plt.title(f"{plot_title}\nMSE: {mean_squared_error(y_data, y_pred):.2f} | R²: {r2_score(y_data, y_pred):.2f}", 
              fontsize=14, fontweight='bold', color='#333333')
    plt.xlabel('Дата', fontsize=12)
    plt.ylabel('Частота згадувань', fontsize=12)

    plt.legend(facecolor='white', framealpha=0.9, edgecolor='black')
    plt.xticks(rotation=30)
    plt.tight_layout()
    
    plt.savefig(file_out, dpi=150) 
    plt.close()

# Аналіз трендів для загальної суми та топ-3 слів
def run_trends_analysis(df):
    print("Розрахунок трендів")
    df['date_obj'] = pd.to_datetime(df['дата'], format='%d.%m.%Y')
    
    # 1. Загальна динаміка
    daily_sum = df.groupby('date_obj')['сума топ-5 термінів'].sum().reset_index()
    make_prediction_plot(daily_sum['date_obj'], daily_sum['сума топ-5 термінів'], 
                         'Прогноз частоти усіх термінів', 'forecast_total.png')
    
    # 2. Пошук топ-3 слів за весь період
    word_totals = {}
    for _, row in df.iterrows():
        words = [w.strip() for w in row['топ-5 термінів'].split(',')]
        counts = [int(c.strip()) for c in str(row['частота топ-5 тремінів']).split(',')]
        for w, c in zip(words, counts):
            word_totals[w] = word_totals.get(w, 0) + c
            
    top_3_words = sorted(word_totals, key=word_totals.get, reverse=True)[:3]
    print(f"Топ-3 слова для аналізу: {top_3_words}")
    
    # 3. Підготовка даних та графіків для топ-3
    top3_data = []
    for date_val, group in df.groupby('date_obj'):
        day_counts = {word: 0 for word in top_3_words}
        for _, row in group.iterrows():
            words = [w.strip() for w in row['топ-5 термінів'].split(',')]
            counts = [int(c.strip()) for c in str(row['частота топ-5 тремінів']).split(',')]
            for w, c in zip(words, counts):
                if w in top_3_words:
                    day_counts[w] += c
        top3_data.append({'дата': date_val, **day_counts})
        
    df_top3 = pd.DataFrame(top3_data)
    df_top3.to_csv('top3_trends_data.csv', index=False, sep=';')
    
    for word in top_3_words:
        make_prediction_plot(df_top3['дата'], df_top3[word], 
                             f'Прогноз для слова: {word.upper()}', f'forecast_{word}.png')