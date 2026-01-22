from flask import Flask, request, jsonify
from vnpay import create_vnpay_url
from db import get_connection

app = Flask(__name__)

@app.route("/")
def index():
    return {"status": "VNPay backend running"}

# map package_id -> (diamond, price)
PACKAGES = {
    1: (650, 50000),
    2: (1200, 90000),
    3: (2500, 177000),
}

# ================= CREATE PAYMENT =================
@app.route("/create-payment", methods=["POST"])
def create_payment():
    data = request.get_json()

    if not data:
        return {"error": "Missing JSON body"}, 400

    user_id = data.get("user_id")
    package_id = data.get("package_id")

    if not user_id or not package_id:
        return {"error": "Missing user_id or package_id"}, 400

    if package_id not in PACKAGES:
        return {"error": "Invalid package_id"}, 400

    diamond, price = PACKAGES[package_id]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO purchases(user_id, package_id, price, status)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?, 'pending')
    """, user_id, package_id, price)

    row = cursor.fetchone()
    conn.commit()
    conn.close()

    if not row:
        return {"error": "Failed to create payment"}, 500

    payment_id = row[0]

    payment_url = create_vnpay_url(payment_id, price)

    return jsonify({
        "payment_id": payment_id,
        "payment_url": payment_url
    })


# ================= VNPAY RETURN =================
@app.route("/vnpay-return")
def vnpay_return():
    vnp_response = request.args
    response_code = vnp_response.get("vnp_ResponseCode")
    payment_id = vnp_response.get("vnp_TxnRef")

    if not payment_id:
        return "❌ Thiếu payment_id"

    payment_id = int(payment_id)

    conn = get_connection()
    cursor = conn.cursor()

    if response_code == "00":
        cursor.execute("""
            SELECT user_id, package_id FROM purchases WHERE id = ?
        """, payment_id)

        row = cursor.fetchone()
        if not row:
            conn.close()
            return "❌ Không tìm thấy đơn hàng"

        user_id, package_id = row
        diamond, _ = PACKAGES[package_id]

        cursor.execute("""
            UPDATE users
            SET diamons = diamons + ?
            WHERE user_id = ?
        """, diamond, user_id)

        cursor.execute("""
            UPDATE purchases
            SET status = 'success'
            WHERE id = ?
        """, payment_id)

        conn.commit()
        conn.close()
        return "✅ Thanh toán thành công! Bạn có thể quay lại game."

    else:
        cursor.execute("""
            UPDATE purchases
            SET status = 'failed'
            WHERE id = ?
        """, payment_id)

        conn.commit()
        conn.close()
        return "❌ Thanh toán thất bại."


if __name__ == "__main__":
    app.run(debug=True)
