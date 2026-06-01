# Binance Futures Testnet Trading Bot

A production-quality Python CLI trading bot for placing orders on the **Binance USDT-M Futures Testnet**.

---

## Features

- BUY / SELL orders
- MARKET, LIMIT, and **STOP_MARKET** order types
- Input validation with clear error messages
- Structured logging to file + console
- Clean modular architecture (client / orders / validators / CLI)
- Safe — uses testnet only, keys never hardcoded

---

## Folder Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # BinanceClient — auth + testnet config
│   ├── orders.py          # OrderManager — place_market / limit / stop
│   ├── validators.py      # Input validation
│   ├── logging_config.py  # File + console logging setup
│   └── logs/
│       └── trading.log
├── cli.py                 # Argparse entry point
├── test_connection.py     # Ping + balance check
├── .env.example           # Template for credentials
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Installation

```bash
# 1. Clone / copy the project
cd trading_bot

# 2. (Recommended) Create a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Environment Setup

1. Get your **testnet** API keys from [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Copy `.env.example` to `.env`:

```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS / Linux
```

3. Edit `.env` and fill in your keys:

```
API_KEY=your_testnet_api_key_here
API_SECRET=your_testnet_api_secret_here
```

> ⚠️ Never commit `.env` — it's in `.gitignore`.

---

## Test Connection

```bash
python test_connection.py
```

Expected output:
```
✓ Connection successful!
  Testnet USDT Balance : 10000.00
  Total Wallet Balance : 10000.00 USDT
```

---

## How to Run

```bash
python cli.py --symbol <SYMBOL> --side <BUY|SELL> --type <ORDER_TYPE> --quantity <QTY> [--price <PRICE>]
```

---

## Example Commands

```bash
# Market Buy
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Market Sell
python cli.py --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001

# Limit Buy
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 90000

# Limit Sell
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 120000

# Stop Market (Sell if price drops to 95000)
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --quantity 0.001 --price 95000
```

### Output format

```
====================================
ORDER REQUEST
====================================
  Symbol   : BTCUSDT
  Side     : BUY
  Type     : MARKET
  Quantity : 0.001
  Price    : N/A (Market)
====================================

====================================
ORDER RESPONSE
====================================
  Order ID     : 3278941
  Status       : FILLED
  Executed Qty : 0.001
  Avg Price    : 67254.30
====================================

✓ Order Placed Successfully
```

---

## Logging

All activity is logged to `bot/logs/trading.log`:

- **DEBUG** — full request/response payloads
- **INFO**  — order summaries, connection events
- **WARNING** — validation issues
- **ERROR** — API / network failures

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Missing API keys | Clear `.env` error, exits cleanly |
| Invalid symbol / side / type | Validation error printed, no API call made |
| Missing price for LIMIT/STOP | Validation error |
| Binance API rejection | `✗ Order Failed` with reason |
| Network failure | Caught, logged, printed |
| Unexpected exception | Caught, logged, printed |

---

## Assumptions

- Targets **USDT-M Futures Testnet** only (`testnet.binancefuture.com`)
- `timeInForce` defaults to `GTC` for LIMIT orders
- Quantity precision must match the symbol's lot size rules on the testnet
- Python 3.8+ required
