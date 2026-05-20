from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from . import db
from .models import User, Transaction

main_bp = Blueprint('main', __name__)

@main_bp.route('/balance', methods=['GET'])
@jwt_required()
def balance():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    return jsonify({"balance": user.balance}), 200

@main_bp.route('/transfer', methods=['POST'])
@jwt_required()
def transfer():
    user_id = get_jwt_identity()
    data = request.get_json()
    receiver_username = data['receiver']
    amount = float(data['amount'])

    sender = User.query.get(user_id)
    receiver = User.query.filter_by(username=receiver_username).first()

    if not receiver:
        return jsonify({"message": "Receiver not found"}), 404
    if sender.balance < amount:
        return jsonify({"message": "Insufficient funds"}), 400

    sender.balance -= amount
    receiver.balance += amount

    transaction = Transaction(sender_id=sender.id, receiver_id=receiver.id, amount=amount)
    db.session.add(transaction)
    db.session.commit()

    return jsonify({"message": "Transfer successful"}), 200
