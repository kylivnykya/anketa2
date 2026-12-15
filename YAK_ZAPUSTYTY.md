# Як запустити сайт (Python + Flask)

1. Відкрий папку з кодом у VS Code і відкрий термінал (Ctrl + `).
2. Встанови Flask (один раз):
   ```
   pip install flask
   ```
3. Запусти сайт:
   ```
   python app.py
   ```
4. Відкрий у браузері:
   - http://localhost:5000 — анкета (надсилається через jQuery AJAX, відповідь з'являється під формою);
   - http://localhost:5000/zharty — випадковий жарт (XMLHttpRequest);
   - http://localhost:5000/tablytsya — динамічна таблиця з API (бонус).

Після кожного запису на квест у папці `survey` з'являється новий файл `.json`.
Зупинити сервер: Ctrl + C у терміналі.
