
# Autonomous WhatsApp AI Agent for E-Commerce

## Project Overview

An autonomous AI shopping assistant that interacts with
customers through WhatsApp using Gemini AI.

The agent understands Arabic and English messages,
searches products, manages shopping carts, creates orders,
and tracks orders through a real FastAPI backend.

## Technologies

- Python 3.11
- FastAPI
- SQLite
- SQLAlchemy
- Google Gemini API
- Google GenAI SDK
- Neonize
- Requests
- Python Dotenv

## Project Architecture

The project consists of four main layers:

1. Ingress: WhatsApp integration using Neonize.
2. Reasoner: Gemini AI Agent.
3. Tools: Ten Python functions for backend operations.
4. Backend: FastAPI REST API and SQLite database.

## Project Structure

```text
ecommerce-whatsapp-agent/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   └── seed_data.py
│
├── tools.py
├── agent.py
├── bot.py
├── simulate_chat.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation

### 1. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a file named `.env` in the project root.

Copy the contents of `.env.example` into it.

Add your Gemini API key:

```env
GEMINI_API_KEY=your_actual_api_key
```

Never upload your actual `.env` file to GitHub.

## Database Setup

Initialize the database and insert sample products:

```bash
python backend/seed_data.py
```

The database contains three categories and seven sample products.

## Running the Backend

From the project root:

```bash
python -m uvicorn main:app --reload --app-dir backend
```

Open the API documentation:

http://127.0.0.1:8000/docs

## Running the AI Agent

Run the terminal chat simulator:

```bash
python simulate_chat.py
```

The simulator allows customers to interact with the AI Agent without WhatsApp.

## Running the WhatsApp Bot

Make sure the FastAPI backend is running first.

Then execute:

```bash
python bot.py
```

On the first run, link your WhatsApp account using the QR code.

Keep the bot running to receive and respond to customer messages.

## Available AI Tools

The AI Agent provides ten tools:

1. list_categories()
2. search_products()
3. get_product_details()
4. get_customer_cart()
5. add_item_to_cart()
6. remove_cart_item()
7. clear_customer_cart()
8. checkout_cart()
9. track_order()
10. cancel_order()

## Main Features

- Arabic and English conversations.
- Automatic tool selection.
- Multi-tool calling in a single conversation turn.
- Independent customer sessions.
- Real-time product and stock verification.
- Shopping cart management.
- Automated checkout.
- Order tracking and cancellation.
- Stock restoration after order cancellation.
- Zero-hallucination policy for prices and inventory.

## Testing

The project supports two testing methods:

1. Terminal chat simulation.
2. Live WhatsApp integration.

The backend can also be tested through FastAPI Swagger UI.

## Security Notes

- Store API keys in `.env`.
- Never commit `.env` or WhatsApp session files.
- Keep database and session files private.
- Do not share WhatsApp pairing QR codes.

## Project Goal

To build an autonomous WhatsApp shopping assistant
capable of understanding customer requests and executing
real e-commerce operations using multiple backend tools.
