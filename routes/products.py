from flask import Blueprint, jsonify, request
from repositories import ProductRepository

products_bp = Blueprint("products", __name__)


@products_bp.route("/", methods=["GET"])
def list_products():
    prods = ProductRepository.list_all()
    data = [{"id": p.id, "name": p.name, "price": p.price,
             "stock": p.stock, "description": p.description} for p in prods]
    return jsonify(data), 200


@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    p = ProductRepository.get_by_id(product_id)
    if not p:
        return jsonify({"error": "Product not found"}), 404
    return jsonify({"id": p.id, "name": p.name, "price": p.price, "stock": p.stock, "description": p.description}), 200
