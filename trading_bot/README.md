# Trading Bot — Binance Futures Testnet (USDT-M)

A lightweight Python CLI application to place Market, Limit, and Stop-Market orders on the Binance Futures Testnet. Built with clean separation between the API client layer and the CLI layer, structured logging, and robust input validation.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API client wrapper
│   ├── orders.py          # Order placement logic + response formatter
│   ├── validators.py      # Input validation
│   └── logging_config.py  # Logging setup (file + console handlers)
├── cli.py                 # CLI entry point (argparse)
├── logs/                  # Auto-created on first run
│   └── trading_bot_YYYYMMDD.log
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Prerequisites

- Python 3.8+
- pip

### 2. Clone / Download

```bash
git clone https://github.com/paridevani111-gif/trading-bot-binance.git
cd trading-bot-binance/trading_bot
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in with your GitHub account
3. Click **API Key** → generate a key pair
4. Copy your **API Key** and **Secret Key**

### 5. Set Environment Variables

**Linux / macOS:**
```bash
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"
```

**Windows (PowerShell):**
```powershell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_secret_key_here"
```

---

## How to Run

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 69000
```

### Place a STOP_MARKET order (Bonus)

```bash
python cli.py --symbol ETHUSDT --side BUY --type STOP_MARKET --quantity 0.1 --stop-price 3200
```

---

## CLI Arguments

| Argument       | Required | Description                                      |
|----------------|----------|--------------------------------------------------|
| `--symbol`     | Yes      | Trading pair (e.g., `BTCUSDT`, `ETHUSDT`)        |
| `--side`       | Yes      | `BUY` or `SELL`                                  |
| `--type`       | Yes      | `MARKET`, `LIMIT`, or `STOP_MARKET`              |
| `--quantity`   | Yes      | Order quantity (e.g., `0.01`)                    |
| `--price`      | Cond.    | Required for `LIMIT` orders                      |
| `--stop-price` | Cond.    | Required for `STOP_MARKET` orders                |

---

## Sample Output

```
==================================================
  ORDER REQUEST SUMMARY
==================================================
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Quantity    : 0.01
==================================================

==================================================
  ORDER RESPONSE
==================================================
  Order ID    : 3851920741
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Quantity    : 0.01
  Executed Qty: 0.01
  Avg Price   : 67845.20
  Price       : 0
  Time        : 1749394863211
==================================================

  ✓ Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` and also printed to the console (INFO level and above).

Log file includes:
- All API request parameters (excluding signature)
- Full API responses (DEBUG level)
- Order placement summary (INFO level)
- Validation and API errors (ERROR level)

---

## Error Handling

| Scenario                      | Behaviour                                           |
|-------------------------------|-----------------------------------------------------|
| Missing required argument     | argparse shows usage and exits                      |
| Invalid symbol / side / type  | ValidationError printed, exit code 2                |
| LIMIT order without price     | ValidationError printed, exit code 2                |
| Binance API error (e.g. -1121)| BinanceClientError printed, exit code 3             |
| Network timeout / failure     | BinanceClientError printed, exit code 3             |
| Unexpected exception          | Full traceback logged to file, exit code 4          |

---

## Assumptions

- All orders are placed on USDT-M Futures Testnet only.
- API credentials are passed via environment variables (not hardcoded).
- `timeInForce` for LIMIT orders defaults to `GTC` (Good Till Cancelled).
- Quantity precision must match Binance symbol rules; the app does not auto-round quantities.
- The bonus order type implemented is **STOP_MARKET**.

---

## Dependencies

```
requests>=2.31.0
```

No third-party Binance SDK is used — all API calls are raw REST via `requests`.
