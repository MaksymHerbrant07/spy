# 🤖 Telegram бот "Шпигун"

Гра "Шпигун" для Telegram - один гравець отримує роль шпигуна і має вгадати тему, інші знають слово.

## 🚀 Встановлення

1. Клонуйте репозиторій:
```bash
git clone https://github.com/MaksymHerbrant07/spy.git
cd spy
```

2. Створіть віртуальне оточення:
```bash
python -m venv venv
source venv/bin/activate  # На Windows: venv\Scripts\activate
```

3. Встановіть залежності:
```bash
pip install -r requirements.txt
```

4. Створіть файл `.env` на основі `.env.example`:
```bash
cp .env.example .env
```

5. Додайте свій токен бота в файл `.env`:
```
BOT_TOKEN=ваш_токен_від_BotFather
GEMINI_API_KEY=токен_від_Gemini

```

6. Запустіть бота:
```bash
python bot.py
```

## 📦 Деплой на хостинг

### Railway

1. Створіть акаунт на [Railway.app](https://railway.app)
2. Створіть новий проект і підключіть GitHub репозиторій
3. У налаштуваннях проекту додайте змінну оточення:
   - **Name**: `BOT_TOKEN`
   - **Value**: ваш токен від BotFather
4. Railway автоматично визначить Python проект і встановить залежності
5. Додайте команду запуску в налаштуваннях:
   - **Start Command**: `python bot.py`

### Render

1. Створіть акаунт на [Render.com](https://render.com)
2. Створіть новий **Web Service**
3. Підключіть GitHub репозиторій
4. Налаштування:
   - **Environment**: Python 3
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python bot.py`
5. У розділі **Environment Variables** додайте:
   - **Key**: `BOT_TOKEN`
   - **Value**: ваш токен від BotFather

### Heroku

1. Встановіть [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)
2. Створіть файл `Procfile`:
```
worker: python bot.py
```
3. Увійдіть в Heroku:
```bash
heroku login
```
4. Створіть додаток:
```bash
heroku create ваш-назва-бота
```
5. Додайте змінну оточення:
```bash
heroku config:set BOT_TOKEN=ваш_токен_від_BotFather
```
6. Задеплойте:
```bash
git push heroku main
```

### VPS (Ubuntu/Debian)

1. Підключіться до сервера через SSH
2. Встановіть Python та pip:
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv git
```
3. Клонуйте репозиторій:
```bash
git clone https://github.com/MaksymHerbrant07/spy.git
cd spy
```
4. Створіть віртуальне оточення:
```bash
python3 -m venv venv
source venv/bin/activate
```
5. Встановіть залежності:
```bash
pip install -r requirements.txt
```
6. Створіть `.env` файл:
```bash
nano .env
```
Додайте:
```
BOT_TOKEN=ваш_токен_від_BotFather
```
7. Встановіть systemd сервіс для автозапуску:
```bash
sudo nano /etc/systemd/system/spy-bot.service
```

Додайте:
```ini
[Unit]
Description=Spy Telegram Bot
After=network.target

[Service]
Type=simple
User=ваш_користувач
WorkingDirectory=/шлях/до/spy
Environment="PATH=/шлях/до/spy/venv/bin"
ExecStart=/шлях/до/spy/venv/bin/python bot.py
Restart=always

[Install]
WantedBy=multi-user.target
```

8. Запустіть сервіс:
```bash
sudo systemctl daemon-reload
sudo systemctl enable spy-bot
sudo systemctl start spy-bot
```

### PythonAnywhere

1. Створіть акаунт на [PythonAnywhere.com](https://www.pythonanywhere.com)
2. Відкрийте **Consoles** → **Bash**
3. Клонуйте репозиторій:
```bash
git clone https://github.com/MaksymHerbrant07/spy.git
cd spy
```
4. Встановіть залежності:
```bash
pip3.10 install --user -r requirements.txt
```
5. Створіть `.env` файл:
```bash
nano .env
```
Додайте:
```
BOT_TOKEN=ваш_токен_від_BotFather
```
6. Створіть scheduled task:
   - Відкрийте **Tasks**
   - Додайте новий task з командою:
   ```
   cd ~/spy && python3.10 bot.py
   ```
   - Встановіть інтервал (наприклад, щогодини)

## 🔐 Безпека

⚠️ **НІКОЛИ** не публікуйте файл `.env` з токеном в GitHub! Він вже доданий до `.gitignore`.

## 📝 Команди бота

- `/start` - Початок роботи з ботом
- `/join <код>` - Приєднатися до кімнати за кодом

## 🎮 Як грати

1. Створіть кімнату або приєднайтеся до існуючої
2. Оберіть категорію (Професії або Хобі)
3. Оберіть складність (Легко або Важко)
4. Один гравець стає шпигуном і має вгадати тему
5. Інші гравці знають слово і намагаються викрити шпигуна

## 📄 Ліцензія

MIT
