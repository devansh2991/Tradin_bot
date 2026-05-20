# trading_bot

A small command-line utility for placing Binance Futures (USDT-M) orders. Intended for testing order logic against the Binance Futures testnet so you can exercise MARKET and LIMIT orders without risking real funds.

This repository separates the CLI layer from the Binance client and order logic, validates user input, logs API requests/responses, and handles common API/network errors.

## Features

- Place MARKET and LIMIT orders on Binance Futures (BUY and SELL)
- Local input validation for symbol, side, type, quantity and price
- Structured client layer using `python-binance`
- File logging (`trading_bot.log`) with DEBUG-level details for troubleshooting

## Prerequisites

- Python 3.9+ (3.11 recommended)
- `pip` and a virtual environment
- Binance Futures testnet API keys (or mainnet keys if you intend to run live — be careful)

## Quick setup

From the project root (`trading_bot`):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # PowerShell
pip install -r requirements.txt
```

## Configure API keys

Create a `.env` file in the project root (next to `run.py`) with these variables:

```
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
USE_TESTNET=true
```

- If `USE_TESTNET=true` the client will target the Binance Futures testnet endpoint. Make sure you generate keys on https://testnet.binancefuture.com (Testnet keys are different from spot testnet keys).
- If `USE_TESTNET=false` the client will target mainnet — do not use mainnet keys unless you understand the risk and have trading permissions.

Security note: If an API key or secret is exposed (for example, pasted into chat or stored in a shared repo), revoke it immediately in Binance API Management and create a new one.

## Usage

Run the tool with the `run.py` entrypoint. Example market order:

```powershell
python run.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

Example limit order (requires `--price`):

```powershell
python run.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 50000
```

Run `--help` for the full CLI options:

```powershell
python run.py --help
```

What the CLI prints:
- A compact "ORDER REQUEST SUMMARY" showing the request being sent
- An "ORDER RESPONSE DETAILS" block with `orderId`, `status`, `executedQty`, and `avgPrice` when available
- A final summary of returned fields

## Logs

All API requests, responses and internal debug messages are written to `trading_bot.log` in the project root. Console output is kept concise; check the log file for full details when diagnosing problems.

## Troubleshooting

- Error `APIError(code=-2015): Invalid API-key, IP, or permissions for action` — usually means:
	- You're using testnet keys against the mainnet (set `USE_TESTNET=true`), or
	- Your API key does not have Futures/trading permissions, or
	- An IP whitelist on the key prevents your current IP.

- If you see `ModuleNotFoundError: No module named 'dotenv'` the project will still work: `run.py` has a fallback parser for `.env`. However installing `python-dotenv` is recommended for convenience:

```powershell
pip install python-dotenv
```

## Code layout

- `run.py` — project entrypoint that loads `.env` and starts the CLI
- `cli.py` — argument parsing and user-facing output
- `bot/client.py` — Binance client creation and connectivity
- `bot/orders.py` — order construction, submission and response extraction
- `bot/validators.py` — input validators
- `bot/logging_config.py` — file+console logging setup

## Contributing

Small, focused changes are welcome (bug fixes, improved error messages, additional order types). Open an issue or a pull request describing the change.

## License

This project is provided as-is for testing and learning. No warranty implied.

