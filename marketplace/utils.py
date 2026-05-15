from django.conf import settings

def convert_price(price, currency):
    rate = settings.CURRENCIES.get(currency, 1)

    converted = float(price) * rate

    return round(converted, 2)