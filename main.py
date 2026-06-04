from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests

app = FastAPI()

SUPPORTED_CURRENCIES = {
    "USD", "EUR", "RUB", "GBP", "JPY", "CNY",
    "CAD", "AUD", "CHF", "HKD", "SGD", "SEK",
    "NOK", "DKK", "NZD", "MXN", "BRL", "INR",
    "KRW", "TRY", "ZAR", "PLN", "THB", "IDR",
    "AED", "SAR", "MYR", "CZK", "HUF", "ILS",
    "CLP", "ARS", "PKR", "EGP", "UAH", "KZT",
    "VND", "NGN", "BDT", "RON",
}
API_URL = "https://open.er-api.com/v6/latest/USD"

class ConvertRequest(BaseModel):
    from_currency: str
    to_currency: str
    amount: float

@app.post("/convert")
def convert_currency(data: ConvertRequest):
    from_currency = data.from_currency.upper()
    to_currency = data.to_currency.upper()
    amount = data.amount

    if from_currency not in SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная валюта: {from_currency}"
        )

    if to_currency not in SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=400,
            detail=f"Неизвестная валюта: {to_currency}"
        )

    if amount < 0:
        raise HTTPException(
            status_code=400,
            detail="Сумма не может быть отрицательной"
        )

    try:
        response = requests.get(API_URL)
        rates_data = response.json()

        rates = rates_data["rates"]

        usd_amount = amount / rates[from_currency]
        converted_amount = usd_amount * rates[to_currency]

        return {
            "from_currency": from_currency,
            "to_currency": to_currency,
            "amount": amount,
            "converted_amount": round(converted_amount, 2),
            "rate": round(rates[to_currency] / rates[from_currency], 4)
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка получения курсов валют: {str(e)}"
        )