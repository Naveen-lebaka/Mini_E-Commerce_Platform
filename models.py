# models.py
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from utils import OutOfStockError, InsufficientFundsError, PaymentFailedError

# ------------------------
# Domain models
# ------------------------


class Product:
    """
    Simple product model. Matches constructors used by repositories:
    Product(id, name, price, stock, description)
    """

    def __init__(self, id: int, name: str, price: float, stock: int, description: str = ""):
        self.id = int(id)
        self.name = name
        self.price = float(price)
        self.stock = int(stock)
        self.description = description or ""

    def reduce_stock(self, qty: int):
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        if qty > self.stock:
            raise OutOfStockError(f"Not enough stock for product {self.name}")
        self.stock -= qty

    def increase_stock(self, qty: int):
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        self.stock += qty


class User:
    """
    User model with encapsulated balance.
    Repositories create using: User(id, username, email, balance)
    """

    def __init__(self, id: int, username: str, email: Optional[str] = None, balance: float = 0.0):
        self.id = int(id)
        self.username = username
        self.email = email
        self._balance = float(balance)

    def get_balance(self) -> float:
        return self._balance

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive")
        self._balance += float(amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Amount must be positive")
        if amount > self._balance:
            raise InsufficientFundsError("Insufficient balance")
        self._balance -= float(amount)

# ------------------------
# Cart & Items
# ------------------------


class CartItem:
    def __init__(self, product: Product, quantity: int = 1):
        self.product = product
        self.quantity = int(quantity)

    @property
    def subtotal(self) -> float:
        return float(self.product.price) * self.quantity


class Cart:
    """
    In-memory cart object used by the routes/cart module.
    Methods: add_item(product, quantity=1), remove_item(product_id, quantity=None), clear(), items, total
    """

    def __init__(self, user: User):
        self.user = user
        # map product_id -> CartItem
        self._items: Dict[int, CartItem] = {}

    def add_item(self, product: Product, quantity: int = 1):
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        # check stock locally (product.stock should be authoritative)
        if quantity > product.stock:
            raise OutOfStockError(f"Not enough stock for {product.name}")
        if product.id in self._items:
            self._items[product.id].quantity += quantity
        else:
            self._items[product.id] = CartItem(product, quantity)

    def remove_item(self, product_id: int, quantity: Optional[int] = None):
        if product_id not in self._items:
            raise KeyError("Product not in cart")
        if quantity is None or quantity >= self._items[product_id].quantity:
            del self._items[product_id]
        else:
            self._items[product_id].quantity -= quantity

    def clear(self):
        self._items.clear()

    @property
    def items(self) -> List[CartItem]:
        return list(self._items.values())

    @property
    def total(self) -> float:
        return sum(item.subtotal for item in self._items.values())

# ------------------------
# Orders (with inner OrderItem)
# ------------------------


class Order:
    class OrderItem:
        def __init__(self, product_id: int, quantity: int, price: float):
            self.product_id = int(product_id)
            self.quantity = int(quantity)
            self.price = float(price)

        def subtotal(self) -> float:
            return self.price * self.quantity

    def __init__(self, user_id: int, items: List[OrderItem]):
        self.user_id = int(user_id)
        self.items = list(items)
        self.total = sum(i.price * i.quantity for i in self.items)
        self.status = "PENDING"
        self.id: Optional[int] = None  # set by repository when persisted

# ------------------------
# Payment gateway abstractions and implementations
# ------------------------


class PaymentGateway(ABC):
    @abstractmethod
    def process_payment(self, user: "User", amount: float, **kwargs) -> bool:
        """
        Process payment and return True if success.
        May raise InsufficientFundsError or PaymentFailedError.
        """
        raise NotImplementedError


class UPIPayment(PaymentGateway):
    def __init__(self, upi_id: str):
        self.upi_id = upi_id

    def process_payment(self, user: "User", amount: float, **kwargs) -> bool:
        # Simulated UPI: deduct from user's balance
        if amount <= 0:
            raise PaymentFailedError("Invalid payment amount")
        if amount > user.get_balance():
            raise InsufficientFundsError("Not enough balance for UPI")
        user.withdraw(amount)
        return True


class CardPayment(PaymentGateway):
    def __init__(self, card_number: str, cvv: str, expiry: str):
        self.card_number = card_number
        self.cvv = cvv
        self.expiry = expiry

    def process_payment(self, user: "User", amount: float, **kwargs) -> bool:
        # Simulated card flow: we don't touch user's balance
        if amount <= 0:
            raise PaymentFailedError("Invalid amount")
        # simulate rejection for large amounts (example)
        if amount > 5000:
            raise PaymentFailedError(
                "Card processor rejected payment (simulated)")
        return True
