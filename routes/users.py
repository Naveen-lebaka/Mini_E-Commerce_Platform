from flask import Blueprint, jsonify, request
from repositories import UserRepository
from models import User

users_bp = Blueprint("users", __name__)


@users_bp.route("/", methods=["POST"])
def create_user():
    data = request.json or {}
    username = data.get("username")
    email = data.get("email")
    balance = float(data.get("balance", 0.0))
    if not username:
        return jsonify({"error": "username required"}), 400
    user_id = UserRepository.create(username, email, balance)
    return jsonify({"id": user_id, "username": username}), 201


@users_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = UserRepository.get_by_id(user_id)
    if not user:
        return jsonify({"error": "user not found"}), 404
    return jsonify({"id": user.id, "username": user.username, "email": user.email, "balance": user.get_balance()}), 200
