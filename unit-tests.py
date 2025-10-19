import unittest
import sqlite3
from main import validate_good, validate_delivery_point, validate_user, app
import time

class TestFunctions(unittest.TestCase):
    def setUp(self):
        """Подготовка перед тестом: подключение к существующей базе."""
        self.conn = sqlite3.connect('BD/BaseGoods.db', timeout=10.0)  # Увеличен таймаут для избежания блокировки
        self.cursor = self.conn.cursor()
        self.client = app.test_client()

    def tearDown(self):
        """Очистка после теста: закрытие соединения и откат изменений."""
        self.conn.rollback()  # Откат изменений для сохранения исходного состояния
        self.conn.close()

    def test_good_correct_data(self):
        """Тест корректных данных для товара."""
        is_valid, message = validate_good("Стул", "3000")
        self.assertTrue(is_valid)
        self.assertIsNone(message)

    def test_good_empty_name(self):
        """Тест пустого названия товара."""
        is_valid, message = validate_good("", "3000")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Название должно быть непустой строкой")

    def test_good_price_too_low(self):
        """Тест цены ниже допустимого диапазона."""
        is_valid, message = validate_good("Стул", "1000")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Цена должна быть в диапазоне от 2000 до 200000")

    def test_good_price_too_high(self):
        """Тест цены выше допустимого диапазона."""
        is_valid, message = validate_good("Стул", "300000")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Цена должна быть в диапазоне от 2000 до 200000")

    def test_good_invalid_price(self):
        """Тест некорректного типа цены."""
        is_valid, message = validate_good("Стул", "abc")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Цена должна быть числом")

    def test_delivery_point_correct_data(self):
        """Тест корректных данных для пункта доставки."""
        is_valid, message = validate_delivery_point("Москва", "1000")
        self.assertTrue(is_valid)
        self.assertIsNone(message)

    def test_delivery_point_empty_destination(self):
        """Тест пустого пункта назначения."""
        is_valid, message = validate_delivery_point("", "1000")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Пункт назначения должен быть непустой строкой")

    def test_delivery_point_negative_cost(self):
        """Тест отрицательной стоимости доставки."""
        is_valid, message = validate_delivery_point("Москва", "-100")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Стоимость доставки не может быть отрицательной")

    def test_delivery_point_invalid_cost(self):
        """Тест некорректного типа стоимости."""
        is_valid, message = validate_delivery_point("Москва", "abc")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Стоимость доставки должна быть числом")

    def test_user_correct_data(self):
        """Тест корректных данных для пользователя."""
        is_valid, message = validate_user("Иван", "ivan@example.com", "password123")
        self.assertTrue(is_valid)
        self.assertIsNone(message)

    def test_user_empty_username(self):
        """Тест пустого имени пользователя."""
        is_valid, message = validate_user("", "ivan@example.com", "password123")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Имя пользователя должно быть непустой строкой")

    def test_user_invalid_email(self):
        """Тест некорректного email."""
        is_valid, message = validate_user("Иван", "invalid-email", "password123")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Неверный формат email")

    def test_user_short_password(self):
        """Тест короткого пароля."""
        is_valid, message = validate_user("Иван", "ivan@example.com", "pass")
        self.assertFalse(is_valid)
        self.assertEqual(message, "Пароль должен содержать не менее 6 символов")

    def test_add_good(self):
        """Тест маршрута добавления товара."""
        data = {'name': 'Стул', 'price': '3000'}
        response = self.client.post('/add_good', data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        time.sleep(1)  # Краткая пауза для избежания блокировки
        self.cursor.execute("SELECT name FROM goods WHERE name = ?", ("Стул",))
        result = self.cursor.fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Стул')

    def test_add_delivery_point(self):
        """Тест маршрута добавления пункта доставки."""
        data = {'destination': 'Москва', 'delivery_cost': '1000'}
        response = self.client.post('/add_delivery_point', data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        time.sleep(1)  # Краткая пауза для избежания блокировки
        self.cursor.execute("SELECT destination FROM delivery_points WHERE destination = ?", ("Москва",))
        result = self.cursor.fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Москва')

    def test_add_user(self):
        """Тест маршрута регистрации пользователя."""
        data = {'username': 'Иван', 'email': 'ivan2@example.com', 'password': 'password123'}
        response = self.client.post('/register', data=data, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        time.sleep(1)  # Краткая пауза для избежания блокировки
        self.cursor.execute("SELECT username FROM users WHERE username = ?", ("Иван",))
        result = self.cursor.fetchone()
        self.assertIsNotNone(result)
        self.assertEqual(result[0], 'Иван')

if __name__ == '__main__':
    unittest.main()