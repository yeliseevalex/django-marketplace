from django.conf import settings
import requests
from django.core.cache import cache

MONO_API_KEY = settings.MONO_API_KEY

def get_mono_rate():
    cashed = cache.get('mono_rate')

    if cashed:
        return cashed

    response = requests.get(MONO_API_KEY)
    data = response.json()

    rates = {}

    for item in data:
        if item["currencyCodeA"] == 840 and item["currencyCodeB"] == 980:
            rates["UAH"] = item["rateSell"]

        if item["currencyCodeA"] == 978 and item["currencyCodeB"] == 840:
            rates["EUR"] = item["rateSell"]

    rates["USD"] = 1
    cache.set("mono_rate", rates, 60*60*24)
    return rates

def convert_price(price, currency):
    rates = get_mono_rate()

    if currency not in rates:
        return round(price, 2)

    converted = float(price) * rates[currency]

    return round(converted, 2)