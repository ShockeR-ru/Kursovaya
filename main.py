from flask import Flask, render_template, request, redirect, url_for, session
import logging
import sqlite3
import hashlib
from datetime import datetime
import re

# Настройка логирования
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('server.log'),
        logging.StreamHandler()
    ]
)

# Создание и инициализация приложения Flask
app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Необходим для сессий, замените на случайный ключ в продакшене

# Создание и инициализация БД
with sqlite3.connect('BD/BaseGoods.db') as BaseGoods:
    cursor = BaseGoods.cursor()
    logging.debug("Начало инициализации базы данных")

    # Таблица 1: Товары и их себестоимость
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS goods (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price INTEGER NOT NULL CHECK (price BETWEEN 2000 AND 200000)
        )
    """)
    logging.debug("Таблица goods создана")

    # Таблица 3: Пункты доставки готового товара
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS delivery_points (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            destination TEXT NOT NULL,
            delivery_cost INTEGER NOT NULL
        )
    """)
    logging.debug("Таблица delivery_points создана")

    # Таблица 4: Пользователи
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
    logging.debug("Таблица users создана")

    BaseGoods.commit()
    logging.info("База данных инициализирована успешно")

# Функция хеширования пароля
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Функции валидации
def validate_good(name, price):
    """Проверка данных для товара."""
    if not name or not isinstance(name, str) or not name.strip():
        return False, "Название должно быть непустой строкой"
    try:
        price = int(price)
        if not (2000 <= price <= 200000):
            return False, "Цена должна быть в диапазоне от 2000 до 200000"
        return True, None
    except (ValueError, TypeError):
        return False, "Цена должна быть числом"

def validate_delivery_point(destination, delivery_cost):
    """Проверка данных для пункта доставки."""
    if not destination or not isinstance(destination, str) or not destination.strip():
        return False, "Пункт назначения должен быть непустой строкой"
    try:
        delivery_cost = int(delivery_cost)
        if delivery_cost < 0:
            return False, "Стоимость доставки не может быть отрицательной"
        return True, None
    except (ValueError, TypeError):
        return False, "Стоимость доставки должна быть числом"

def validate_user(username, email, password):
    """Проверка данных для пользователя."""
    if not username or not isinstance(username, str) or not username.strip():
        return False, "Имя пользователя должно быть непустой строкой"
    if not email or not isinstance(email, str) or not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        return False, "Неверный формат email"
    if not password or not isinstance(password, str) or len(password) < 6:
        return False, "Пароль должен содержать не менее 6 символов"
    return True, None

# Получение списка всех пользователей
def get_all_users():
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT username, email FROM users")
        return cursor.fetchall()

# Получение списка товаров с ID
def get_all_goods():
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price FROM goods")
        return cursor.fetchall()

# Получение списка пунктов доставки с ID
def get_all_delivery_points():
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, destination, delivery_cost FROM delivery_points")
        return cursor.fetchall()

# Добавление нового товара
@app.route('/add_good', methods=['POST'])
def add_good():
    logging.debug("Обработка запроса для пути: /add_good")
    name = request.form['name']
    price = request.form['price']
    is_valid, message = validate_good(name, price)
    if not is_valid:
        return message, 400
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO goods (name, price) VALUES (?, ?)", (name, price))
        conn.commit()
    return redirect(url_for('employee'))

# Обновление товара
@app.route('/update_good', methods=['POST'])
def update_good():
    logging.debug("Обработка запроса для пути: /update_good")
    id = request.form['id']
    name = request.form['name']
    price = request.form['price']
    is_valid, message = validate_good(name, price)
    if not is_valid:
        return message, 400
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE goods SET name = ?, price = ? WHERE id = ?", (name, price, id))
        conn.commit()
    return redirect(url_for('employee'))

# Удаление товара
@app.route('/delete_good', methods=['POST'])
def delete_good():
    logging.debug("Обработка запроса для пути: /delete_good")
    id = request.form['id']
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM goods WHERE id = ?", (id,))
        conn.commit()
    return redirect(url_for('employee'))

# Добавление нового пункта доставки
@app.route('/add_delivery_point', methods=['POST'])
def add_delivery_point():
    logging.debug("Обработка запроса для пути: /add_delivery_point")
    destination = request.form['destination']
    delivery_cost = request.form['delivery_cost']
    is_valid, message = validate_delivery_point(destination, delivery_cost)
    if not is_valid:
        return message, 400
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO delivery_points (destination, delivery_cost) VALUES (?, ?)", (destination, delivery_cost))
        conn.commit()
    return redirect(url_for('employee'))

# Обновление пункта доставки
@app.route('/update_delivery_point', methods=['POST'])
def update_delivery_point():
    logging.debug("Обработка запроса для пути: /update_delivery_point")
    id = request.form['id']
    destination = request.form['destination']
    delivery_cost = request.form['delivery_cost']
    is_valid, message = validate_delivery_point(destination, delivery_cost)
    if not is_valid:
        return message, 400
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("UPDATE delivery_points SET destination = ?, delivery_cost = ? WHERE id = ?", (destination, delivery_cost, id))
        conn.commit()
    return redirect(url_for('employee'))

# Удаление пункта доставки
@app.route('/delete_delivery_point', methods=['POST'])
def delete_delivery_point():
    logging.debug("Обработка запроса для пути: /delete_delivery_point")
    id = request.form['id']
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM delivery_points WHERE id = ?", (id,))
        conn.commit()
    return redirect(url_for('employee'))

# Определение маршрутов
@app.route('/')
def home():
    logging.debug("Обработка запроса для пути: /")
    message = request.args.get('message')
    user = session.get('user') if 'user' in session else None
    return render_template('home.html', message=message, user=user)

@app.route('/goods')
def goods():
    logging.debug("Обработка запроса для пути: /goods")
    goods_list = get_all_goods()
    return render_template('goods.html', goods=goods_list)

@app.route('/delivery')
def delivery():
    logging.debug("Обработка запроса для пути: /delivery")
    delivery_points = get_all_delivery_points()
    return render_template('delivery.html', delivery_points=delivery_points)

@app.route('/health')
def health():
    logging.debug("Обработка запроса для пути: /health")
    current_time = datetime.now().strftime("%I:%M %p JST, %d %B %Y")  # 12:50 AM JST, 06 October 2025
    return render_template('health.html', current_time=current_time)

@app.route('/users')
def users():
    logging.debug("Обработка запроса для пути: /users")
    users_list = get_all_users()
    return render_template('users.html', users=users_list)

@app.route('/employee')
def employee():
    logging.debug("Обработка запроса для пути: /employee")
    goods_list = get_all_goods()
    delivery_points = get_all_delivery_points()
    return render_template('employee.html', goods=goods_list, delivery_points=delivery_points)

@app.route('/register', methods=['POST'])
def register():
    logging.debug("Обработка запроса для пути: /register")
    username = request.form['username']
    email = request.form['email']
    password = request.form['password']

    # Валидация данных пользователя
    is_valid, message = validate_user(username, email, password)
    if not is_valid:
        return message, 400

    # Проверка на дубликат email
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT email FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            logging.warning(f"Попытка регистрации с существующим email: {email}")
            return redirect(url_for('home', message="Этот email уже зарегистрирован!"))

    # Хеширование пароля
    hashed_password = hash_password(password)

    # Сохранение в БД и установка сессии
    with sqlite3.connect('BD/BaseGoods.db') as conn:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                       (username, email, hashed_password))
        conn.commit()
        logging.info(f"Новый пользователь зарегистрирован: {username}, {email}")
        session['user'] = {'username': username, 'email': email}

    return redirect(url_for('home', message="Регистрация успешна!"))

if __name__ == '__main__':
    logging.debug("Запуск Flask приложения")
    app.run(port=6060, debug=True)