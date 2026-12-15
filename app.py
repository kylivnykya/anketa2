# ===== Сайт «Квест-кімната» на Python + Flask (ЛР7: AJAX) =====
# Запуск: python app.py, потім відкрити http://localhost:5000

import os
import re
import json
from datetime import datetime

from flask import Flask, render_template, request, redirect

# Підключаємо власний модуль з квестами та питаннями (файл dani.py)
from dani import kvesty, pytannya

app = Flask(__name__)

# Папка survey поруч із цим файлом
PAPKA_SURVEY = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'survey')


# ===== Сторінка з анкетою =====
@app.route('/')
def anketa():
    # Передаємо питання в шаблон templates/index.html
    return render_template('index.html', pytannya=pytannya)


# ===== Сторінка з випадковими жартами (XMLHttpRequest) =====
@app.route('/zharty')
def zharty():
    return render_template('zharty.html')


# ===== Сторінка з динамічною таблицею (jQuery, бонус) =====
@app.route('/tablytsya')
def tablytsya():
    return render_template('tablytsya.html')


# ===== Обробка анкети, яку надсилає jQuery (AJAX-запит методом POST) =====
# Відповідь — шматок HTML, який jQuery показує на тій самій сторінці
@app.route('/submit', methods=['GET', 'POST'])
def submit():
    # Якщо сторінку відкрили не через форму — повертаємо на анкету
    if request.method != 'POST':
        return redirect('/')

    # 1. Отримуємо та перевіряємо дані з форми
    imya = request.form.get('imya', '').strip()
    email = request.form.get('email', '').strip()

    pomylky = []  # сюди записуємо помилки

    if imya == '':
        pomylky.append("Вкажіть своє ім'я.")
    # Проста перевірка email: щось@щось.щось
    if not re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', email):
        pomylky.append('Вкажіть правильний email.')

    # Збираємо відповіді на всі питання
    vybir = {}      # ключ питання -> обраний варіант
    vidpovidi = []  # текст питання + текст відповіді (для збереження у файл)

    for kluch, pytannya_dani in pytannya.items():
        znachennya = request.form.get(kluch, '')

        # Перевіряємо, що такий варіант справді існує
        if znachennya not in pytannya_dani['varianty']:
            pomylky.append('Дайте відповідь на питання: «' + pytannya_dani['tekst'] + '»')
            continue

        vybir[kluch] = znachennya
        vidpovidi.append({
            'pytannya': pytannya_dani['tekst'],
            'vidpovid': pytannya_dani['varianty'][znachennya],
        })

    # Страшилка — тільки для учасників від 13 років
    if vybir.get('kvest') == 'pryvydy' and vybir.get('vik') in ['do7', 'do12']:
        pomylky.append('Квест «Дім з привидами» доступний лише з 13 років. Оберіть інший квест.')

    # Якщо є помилки — показуємо їх
    if len(pomylky) > 0:
        return render_template('vidpovid.html', pomylky=pomylky)

    # 2. Помилок немає — формуємо підтвердження і зберігаємо файл
    kvest = kvesty[vybir['kvest']]
    format_gry = pytannya['format']['varianty'][vybir['format']]
    skladnist = pytannya['skladnist']['varianty'][vybir['skladnist']]
    komanda = pytannya['komanda']['varianty'][vybir['komanda']]

    # Дата й час заповнення
    zaraz = datetime.now()
    data_chas = zaraz.strftime('%d.%m.%Y %H:%M:%S')

    # Створюємо папку survey, якщо її ще немає
    os.makedirs(PAPKA_SURVEY, exist_ok=True)

    # Ім'я файлу: дата_час_ім'я.json (зайві символи з імені замінюємо на _)
    bezpechne_imya = re.sub(r'[^\w-]+', '_', imya)
    imya_faylu = zaraz.strftime('%Y-%m-%d_%H-%M-%S') + '_' + bezpechne_imya + '.json'

    # Дані, які записуємо у файл
    dani_dlya_faylu = {
        'imya': imya,
        'email': email,
        'data_zapovnennya': data_chas,
        'vidpovidi': vidpovidi,
    }

    # Записуємо JSON у файл (з українськими літерами та гарними відступами)
    with open(os.path.join(PAPKA_SURVEY, imya_faylu), 'w', encoding='utf-8') as fajl:
        json.dump(dani_dlya_faylu, fajl, ensure_ascii=False, indent=4)

    # Повертаємо підтвердження для блоку #vidpovid
    return render_template(
        'vidpovid.html',
        pomylky=[],
        imya=imya,
        kvest=kvest,
        format_gry=format_gry,
        skladnist=skladnist,
        komanda=komanda,
        data_chas=data_chas,
        imya_faylu=imya_faylu,
    )


# Запуск вбудованого сервера Flask
if __name__ == '__main__':
    app.run(debug=True)
