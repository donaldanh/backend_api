import hmac
import hashlib
import urllib.parse
import datetime

VNP_TMN_CODE = "XXXXXXX"          # sandbox code
VNP_HASH_SECRET = "YYYYYYYY"      # sandbox secret
VNP_URL = "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html"
VNP_RETURN_URL = "http://127.0.0.1:5000/vnpay-return"

def create_vnpay_url(payment_id, amount):
    vnp_params = {
        "vnp_Version": "2.1.0",
        "vnp_Command": "pay",
        "vnp_TmnCode": VNP_TMN_CODE,
        "vnp_Amount": str(amount * 100),   # 🔥 nhân 100
        "vnp_CurrCode": "VND",
        "vnp_TxnRef": str(payment_id),      # 🔥 string
        "vnp_OrderInfo": f"Thanh toan don hang {payment_id}",
        "vnp_OrderType": "other",
        "vnp_Locale": "vn",
        "vnp_ReturnUrl": VNP_RETURN_URL,
        "vnp_IpAddr": "127.0.0.1",
        "vnp_CreateDate": datetime.datetime.now().strftime("%Y%m%d%H%M%S"),
    }

    # sort params
    sorted_params = sorted(vnp_params.items())

    query_string = urllib.parse.urlencode(sorted_params)

    hash_data = "&".join(f"{k}={v}" for k, v in sorted_params)

    secure_hash = hmac.new(
        VNP_HASH_SECRET.encode(),
        hash_data.encode(),
        hashlib.sha512
    ).hexdigest()

    payment_url = f"{VNP_URL}?{query_string}&vnp_SecureHash={secure_hash}"
    return payment_url
