from db import get_conn
from models import Product, Order
from decimal import Decimal


class ProductRepository:
    @staticmethod
    def list_all():
        conn = get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, name, description, price, stock FROM products")
            rows = cursor.fetchall()
            return [Product(row['id'], row['name'], float(row['price']), row['stock'], row['description']) for row in rows]
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_by_id(product_id: int):
        conn = get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, name, description, price, stock FROM products WHERE id=%s", (product_id,))
            row = cursor.fetchone()
            if not row:
                return None
            return Product(row['id'], row['name'], float(row['price']), row['stock'], row['description'])
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_stock(product_id: int, new_stock: int):
        conn = get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE products SET stock=%s WHERE id=%s", (new_stock, product_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()


class UserRepository:
    @staticmethod
    def get_by_id(user_id: int):
        conn = get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT id, username, email, balance FROM users WHERE id=%s", (user_id,))
            row = cursor.fetchone()
            if not row:
                return None
            from models import User
            return User(row['id'], row['username'], row['email'], float(row['balance']))
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def create(username: str, email: str = None, balance: float = 0.0):
        conn = get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, email, balance) VALUES (%s,%s,%s)", (username, email, balance))
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_balance(user_id: int, new_balance: float):
        conn = get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE users SET balance=%s WHERE id=%s",
                           (Decimal(str(new_balance)), user_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()


class OrderRepository:
    @staticmethod
    def create_order(user_id: int, items: list):
        """
        items: list of dicts: {'product_id': id, 'quantity': q, 'price': price}
        """
        conn = get_conn()
        cursor = conn.cursor()
        try:
            total = sum(float(i['price']) * int(i['quantity']) for i in items)
            cursor.execute(
                "INSERT INTO orders (user_id, total, status) VALUES (%s, %s, %s)", (user_id, total, "PENDING"))
            order_id = cursor.lastrowid
            for it in items:
                cursor.execute(
                    "INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s,%s,%s,%s)",
                    (order_id, it['product_id'], it['quantity'], it['price'])
                )
            conn.commit()
            return order_id
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def set_status(order_id: int, status: str):
        conn = get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE orders SET status=%s WHERE id=%s", (status, order_id))
            conn.commit()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_order(order_id: int):
        conn = get_conn()
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM orders WHERE id=%s", (order_id,))
            return cursor.fetchone()
        finally:
            cursor.close()
            conn.close()


class PaymentRepository:
    @staticmethod
    def insert_payment(order_id: int, method: str, amount: float, status: str):
        conn = get_conn()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO payments (order_id, method, amount, status) VALUES (%s,%s,%s,%s)",
                           (order_id, method, amount, status))
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()
