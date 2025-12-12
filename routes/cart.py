from flask import Blueprint, request, jsonify
from repositories import ProductRepository, UserRepository
from models import Cart, Product
from utils import OutOfStockError

cart_bp = Blueprint("cart", __name__)

# simple in-memory cart store: user_id -> Cart
_cart_store: dict[int, Cart] = {}


def get_cart_for_user(user_id: int):
    if user_id not in _cart_store:
        user = UserRepository.get_by_id(user_id)
        if not user:
            return None
        _cart_store[user_id] = Cart(user)
    return _cart_store[user_id]


@cart_bp.route("/<int:user_id>/add", methods=["POST"])
def add_to_cart(user_id):
    data = request.json or {}
    product_id = data.get("product_id")
    qty = int(data.get("quantity", 1))
    if not product_id:
        return jsonify({"error": "product_id required"}), 400
    product = ProductRepository.get_by_id(product_id)
    if not product:
        return jsonify({"error": "product not found"}), 404
    if qty > product.stock:
        return jsonify({"error": "not enough stock"}), 400
    cart = get_cart_for_user(user_id)
    if cart is None:
        return jsonify({"error": "user not found"}), 404
    cart.add_item(product, qty)
    return jsonify({"message": "added", "cart_total": cart.total}), 200


@cart_bp.route("/<int:user_id>", methods=["GET"])
def view_cart(user_id):
    cart = get_cart_for_user(user_id)
    if cart is None:
        return jsonify({"error": "user not found"}), 404
    items = [{"product_id": it.product.id, "name": it.product.name, "quantity": it.quantity,
              "price": it.product.price, "subtotal": it.subtotal} for it in cart.items]
    return jsonify({"items": items, "total": cart.total}), 200


@cart_bp.route("/<int:user_id>/clear", methods=["POST"])
def clear_cart(user_id):
    cart = get_cart_for_user(user_id)
    if cart is None:
        return jsonify({"error": "user not found"}), 404
    cart.clear()
    return jsonify({"message": "cart cleared"}), 200
