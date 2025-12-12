from .cart import _cart_store
from flask import Blueprint, request, jsonify
from repositories import ProductRepository, UserRepository, OrderRepository, PaymentRepository
from models import Order, UPIPayment, CardPayment
from utils import OutOfStockError, InsufficientFundsError, PaymentFailedError

orders_bp = Blueprint("orders", __name__)

# We'll reference the in-memory carts from cart module


@orders_bp.route("/<int:user_id>/create", methods=["POST"])
def create_order(user_id):
    data = request.json or {}
    payment_method = data.get("payment_method", "card")  # 'upi' or 'card'
    card_details = data.get("card") or {}
    upi_id = data.get("upi_id")
    # get cart
    cart = _cart_store.get(user_id)
    if not cart or not cart.items:
        return jsonify({"error": "cart is empty"}), 400

    # Validate stock again and prepare order items
    items_for_order = []
    from repositories import ProductRepository
    for ci in cart.items:
        p = ProductRepository.get_by_id(ci.product.id)
        if p is None:
            return jsonify({"error": f"product {ci.product.id} not found"}), 404
        if ci.quantity > p.stock:
            return jsonify({"error": f"not enough stock for {p.name}"}), 400
        items_for_order.append(
            {"product_id": p.id, "quantity": ci.quantity, "price": p.price})

    # create order in DB
    order_id = OrderRepository.create_order(user_id, items_for_order)

    # reduce stock in DB
    for it in items_for_order:
        p = ProductRepository.get_by_id(it["product_id"])
        new_stock = p.stock - it["quantity"]
        ProductRepository.update_stock(p.id, new_stock)

    # process payment
    order_total = sum(it["price"] * it["quantity"] for it in items_for_order)
    user = UserRepository.get_by_id(user_id)
    try:
        if payment_method.lower() == "upi":
            if not upi_id:
                raise PaymentFailedError("UPI id required for UPI payments")
            pg = UPIPayment(upi_id)
            pg.process_payment(user, order_total)
            PaymentRepository.insert_payment(
                order_id, "UPI", order_total, "SUCCESS")
            OrderRepository.set_status(order_id, "PAID")
        else:
            # card
            cardnum = card_details.get("number", "")
            cvv = card_details.get("cvv", "")
            exp = card_details.get("expiry", "")
            pg = CardPayment(cardnum, cvv, exp)
            pg.process_payment(user, order_total)
            PaymentRepository.insert_payment(
                order_id, "CARD", order_total, "SUCCESS")
            OrderRepository.set_status(order_id, "PAID")
    except InsufficientFundsError as e:
        PaymentRepository.insert_payment(
            order_id, payment_method.upper(), order_total, "FAILED_INSUFFICIENT")
        OrderRepository.set_status(order_id, "PAYMENT_FAILED")
        return jsonify({"error": str(e)}), 402
    except PaymentFailedError as e:
        PaymentRepository.insert_payment(
            order_id, payment_method.upper(), order_total, "FAILED")
        OrderRepository.set_status(order_id, "PAYMENT_FAILED")
        return jsonify({"error": "Payment failed: " + str(e)}), 402
    except Exception as e:
        PaymentRepository.insert_payment(
            order_id, payment_method.upper(), order_total, "FAILED")
        OrderRepository.set_status(order_id, "PAYMENT_FAILED")
        return jsonify({"error": "Unexpected error: " + str(e)}), 500

    # clear cart on success
    cart.clear()
    return jsonify({"message": "order created and paid", "order_id": order_id, "total": order_total}), 201


@orders_bp.route("/<int:order_id>", methods=["GET"])
def get_order(order_id):
    o = OrderRepository.get_order(order_id)
    if not o:
        return jsonify({"error": "not found"}), 404
    return jsonify(o), 200
