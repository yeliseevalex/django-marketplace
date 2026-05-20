import requests
from django.conf import settings

MONO_URL = "https://api.monobank.ua/api/merchant/invoice/create"

def create_mono_payment(order):
    headers = {
        "X-Token": settings.MONO_TOKEN
    }

    amount = int(order.total_price * 100)

    data = {
        "amount": amount,
        "merchantPaymInfo": {
            "reference": str(order.id),
            "destination": f"Order payment {order.product.title}",
        },
        "redirectUrl": f"http://127.0.0.1:8000/payment/success/{order.id}",
        "webHookUrl": "http://127.0.0.1:8000/payment/webhook",
    }

    response = requests.post(
        MONO_URL,
        headers=headers,
        json=data
    )

    return response.json()