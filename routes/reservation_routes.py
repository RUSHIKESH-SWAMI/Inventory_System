from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
from db import get_connection

reservation_bp = Blueprint("reservation", __name__)

@reservation_bp.route("/reserve", methods=["POST"])
def reserve_stock():
    data = request.json
    conn = get_connection()
    cur = conn.cursor()

    product_id = data["product_id"]
    qty = data["quantity"]

    # get total stock
    cur.execute("SELECT total_stock FROM products WHERE product_id=%s", (product_id,))
    product = cur.fetchone()

    if not product:
        return jsonify({"error": "Product not found"}), 404

    total_stock = product[0]

    # active reservations
    cur.execute("""
        SELECT COALESCE(SUM(quantity), 0)
        FROM stock_reservations
        WHERE product_id=%s
        AND status='ACTIVE'
        AND expires_at > NOW()
    """, (product_id,))
    reserved = cur.fetchone()[0]

    if total_stock - reserved < qty:
        return jsonify({"error": "Insufficient stock"}), 400

    expires_at = datetime.now() + timedelta(minutes=10)

    cur.execute("""
        INSERT INTO stock_reservations
        (product_id, order_id, quantity, status, expires_at)
        VALUES (%s, %s, %s, 'ACTIVE', %s)
    """, (product_id, data["order_id"], qty, expires_at))

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Stock reserved", "expires_at": expires_at})

@reservation_bp.route("/confirm", methods=["POST"])
def confirm_order():
    data = request.json
    order_id = data["order_id"]

    conn = get_connection()
    cur = conn.cursor()

    # Use reservation_id instead of id
    cur.execute("""
        SELECT reservation_id, product_id, quantity
        FROM stock_reservations
        WHERE order_id = %s
          AND status = 'ACTIVE'
          AND expires_at > NOW()
    """, (order_id,))

    reservation = cur.fetchone()

    if not reservation:
        return jsonify({"error": "Invalid or expired reservation"}), 400

    reservation_id, product_id, qty = reservation

    cur.execute(
        "UPDATE products SET total_stock = total_stock - %s WHERE product_id = %s",
        (qty, product_id)
    )

    cur.execute(
        "UPDATE stock_reservations SET status = 'CONFIRMED' WHERE reservation_id = %s",
        (reservation_id,)
    )

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Order confirmed"}), 200
