from flask import Blueprint, request, jsonify
from db import get_connection

product_bp = Blueprint("product", __name__)

@product_bp.route("/product", methods=["POST"])
def add_product():
    data = request.json
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "INSERT INTO products (name, total_stock) VALUES (%s, %s)",
        (data["name"], data["total_stock"])
    )

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Product added"}), 201


@product_bp.route("/stock/<int:product_id>", methods=["GET"])
def get_stock(product_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT total_stock FROM products WHERE product_id=%s", (product_id,))
    total_stock = cur.fetchone()[0]

    cur.execute("""
        SELECT COALESCE(SUM(quantity), 0)
        FROM stock_reservations
        WHERE product_id=%s
        AND status='ACTIVE'
        AND expires_at > NOW()
    """, (product_id,))
    reserved = cur.fetchone()[0]

    cur.close()
    conn.close()

    return jsonify({"available_stock": total_stock - reserved})
