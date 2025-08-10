import json
from python_bitvavo_api.bitvavo import Bitvavo

# خواندن config.json
with open("config.json") as f:
    config = json.load(f)

APIKEY = config["APIKEY"]
APISECRET = config["APISECRET"]

bitvavo = Bitvavo({
    'APIKEY': APIKEY,
    'APISECRET': APISECRET,
    'RESTURL': config["RESTURL"],
    'WSURL': config["WSURL"],
    'ACCESSWINDOW': config["ACCESSWINDOW"],
    'DEBUGGING': config["DEBUGGING"]
})

market = "BTC-EUR"
ticker = bitvavo.tickerPrice({'market': market})
print("📊 قیمت BTC/EUR:", ticker)
