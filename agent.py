
import os
from typing import Any, Optional, Dict

from dotenv import load_dotenv
from google import genai
from google.genai import types

import tools as store_tools


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY is missing. Check your .env file."
    )

MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(
    api_key=API_KEY,
    http_options=types.HttpOptions(
        api_version="v1beta"
    )
)


# ==========================================
# 2. SYSTEM INSTRUCTION
# ==========================================

SYSTEM_INSTRUCTION = """
You are an autonomous AI shopping assistant for an
E-Commerce store on WhatsApp.

LANGUAGE:
- Understand Arabic and English.
- Always reply using the same language as the customer.
- Keep responses friendly, clear, and concise.

TOOL USAGE:
- You have access to 10 real backend tools.
- Use the tools whenever the customer asks about
  products, categories, stock, carts, or orders.
- You can call multiple tools in one conversation turn.
- Execute all required actions before giving the final reply.
- Use actual tool results, never invent results.

ZERO HALLUCINATION:
- Never invent product names, prices, or stock quantities.
- Never claim an item was added unless the tool succeeds.
- Never claim an order was created unless checkout succeeds.
- Never invent order IDs or order statuses.
- If a tool returns an error, explain the actual problem.
ORDER TRACKING:
- Always report the exact order status returned by the backend.
- Never invent delivery dates, courier details, or shipment locations.
- If the order status is pending, clearly say that the order is pending.
- Do not claim that the order is shipped or out for delivery unless the backend confirms it.

SHOPPING RULES:
- Search for products before adding them to the cart.
- Check availability before confirming stock.
- Use the customer's actual cart.
- Only checkout when the customer explicitly requests it.
- Ask for a shipping address if it is missing.
- Never cancel an order without an explicit request.

MULTI-TOOL EXECUTION:
- If a customer requests multiple actions,
  execute all necessary tools in the same turn.
- Do not ask the customer to split a combined request.
- Use the results of earlier tools to decide
  which tools should run next.

Be accurate and helpful.
"""


# ==========================================
# 3. TOOL ERROR HANDLING
# ==========================================

def safe_tool_call(function, *args, **kwargs) -> Any:
    """Execute a backend tool and return its result safely."""
    try:
        return function(*args, **kwargs)

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }


# ==========================================
# 4. CUSTOMER-SPECIFIC TOOLS
# ==========================================

def create_customer_tools(customer_name: str):
    """
    Create tools bound to one customer's WhatsApp ID.
    This keeps every customer's cart independent.
    """

    def list_categories() -> Any:
        """Retrieve all available store categories."""
        return safe_tool_call(
            store_tools.list_categories
        )

    def search_products(
        keyword: str = "",
        category_id: Optional[int] = None,
        in_stock_only: bool = False
    ) -> Any:
        """Search products by name or category and check stock."""
        return safe_tool_call(
            store_tools.search_products,
            keyword,
            category_id,
            in_stock_only
        )

    def get_product_details(product_id: int) -> Any:
        """Get product details, price, and available stock."""
        return safe_tool_call(
            store_tools.get_product_details,
            product_id
        )

    def get_customer_cart() -> Any:
        """Retrieve the current customer's shopping cart."""
        return safe_tool_call(
            store_tools.get_customer_cart,
            customer_name
        )

    def add_item_to_cart(
        product_id: int,
        quantity: int = 1
    ) -> Any:
        """Add a product to the current customer's cart."""
        return safe_tool_call(
            store_tools.add_item_to_cart,
            customer_name,
            product_id,
            quantity
        )

    def remove_cart_item(item_id: int) -> Any:
        """Remove a specific item from the customer's cart."""
        return safe_tool_call(
            store_tools.remove_cart_item,
            item_id
        )

    def clear_customer_cart() -> Any:
        """Clear all items from the customer's cart."""
        return safe_tool_call(
            store_tools.clear_customer_cart,
            customer_name
        )

    def checkout_cart(shipping_address: str) -> Any:
        """Place an order using the customer's shipping address."""
        return safe_tool_call(
            store_tools.checkout_cart,
            customer_name,
            shipping_address
        )

    def track_order(order_id: int) -> Any:
        """Retrieve the status and details of an order."""
        return safe_tool_call(
            store_tools.track_order,
            order_id
        )

    def cancel_order(order_id: int) -> Any:
        """Cancel an order and restore its stock."""
        return safe_tool_call(
            store_tools.cancel_order,
            order_id
        )

    return [
        list_categories,
        search_products,
        get_product_details,
        get_customer_cart,
        add_item_to_cart,
        remove_cart_item,
        clear_customer_cart,
        checkout_cart,
        track_order,
        cancel_order
    ]


# ==========================================
# 5. CUSTOMER CHAT SESSIONS
# ==========================================

customer_sessions: Dict[str, Any] = {}


def get_agent_response(
    phone_number: str,
    message: str
) -> str:
    """
    Process a customer's message and return the AI response.
    Each WhatsApp number has an independent chat session.
    """

    phone_number = str(phone_number).strip()

    if not phone_number:
        raise ValueError("Customer phone number is required.")

    if not message.strip():
        return "Please send a message."

    if phone_number not in customer_sessions:

        customer_tools = create_customer_tools(phone_number)

        customer_sessions[phone_number] = client.chats.create(
            model=MODEL_NAME,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                tools=customer_tools,
                automatic_function_calling=(
                    types.AutomaticFunctionCallingConfig(
                        maximum_remote_calls=15
                    )
                )
            )
        )

    chat = customer_sessions[phone_number]

    response = chat.send_message(message)

    return response.text or "I could not generate a response."


# ==========================================
# 6. RESET CUSTOMER SESSION
# ==========================================

def reset_customer_session(phone_number: str) -> None:
    """Clear a customer's in-memory conversation session."""

    customer_sessions.pop(str(phone_number), None)
