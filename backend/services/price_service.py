import requests
from flask_caching import Cache

cache = Cache(config={'CACHE_TYPE': 'SimpleCache'})

class PriceService:
    @staticmethod
    @cache.memoize(timeout=60)  # Cache for 60 seconds
    def get_live_prices(api_key=None):
        """Fetch live FX and commodity prices with fallbacks"""
        try:
            # Forex rates (USD base) - Free API
            forex_response = requests.get(
                "https://api.frankfurter.app/latest?from=USD",
                timeout=3
            )
            forex_data = forex_response.json()

            # Gold price - Alpha Vantage
            gold_price = 1945.50  # Default fallback
            if api_key:
                gold_response = requests.get(
                    f"https://www.alphavantage.co/query?function=GOLD&apikey={YRPY1I09YWW6LI31}",
                    timeout=3
                )
                if 'Realtime Currency Exchange Rate' in gold_response.json():
                    gold_price = float(gold_response.json()["Realtime Currency Exchange Rate"]["5. Exchange Rate"])

            return {
                "USD_EUR": forex_data["rates"]["EUR"],
                "USD_GBP": forex_data["rates"]["GBP"],
                "XAU_USD": gold_price,
                "timestamp": forex_data["date"]
            }
        except Exception as e:
            # Fallback data if APIs fail
            return {
                "USD_EUR": 0.85,
                "USD_GBP": 0.75,
                "XAU_USD": 1945.50,
                "timestamp": "2023-07-20"
            }

PRICE_TRIGGERS = {
    "gold": ["gold", "xau", "precious metal"],
    "forex": ["usd", "euro", "pound", "fx", "exchange rate"]
}