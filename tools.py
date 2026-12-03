
import requests
from typing import Any, Dict, List, Optional

BASE_URL = "http://127.0.0.1:8000"


def _make_request(
    method: str,
    endpoint: str,
    **kwargs: Any
) -> Any:
    """Send an HTTP request to the E-Commerce Backend API."""
    url = f"{BASE_URL}{endpoint}"

    try:
        response = requests.request(
            method=method,
            url=url,
            timeout=15,
            **kwargs
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.HTTPError as error:
        try:
            details = response.json()
        except ValueError:
            details = response.text

        raise RuntimeError(f"Backend API error: {details}") from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(f"Could not connect to backend: {error}") from error


def list_categories() -> List[Dict[str, Any]]:
    """Retrieve all available store categories."""
    return _make_request("GET", "/categories")


def search_products(
    keyword: str = "",
    category_id: Optional[int] = None,
    in_stock_only: bool = False
) -> List[Dict[str, Any]]:
    """Search products by name, category, and stock availability."""
    params = {
        "search": keyword or None,
        "category_id": category_id,
        "in_stock_only": in_stock_only
    }

    return _make_request("GET", "/products", params=params)


def get_product_details(product_id: int) -> Dict[str, Any]:
    """Retrieve detailed information about a specific product."""
    return _make_request("GET", f"/products/{product_id}")


def get_customer_cart(customer_name: str) -> Dict[str, Any]:
    """Retrieve a customer's cart and total price."""
    return _make_request("GET", f"/cart/{customer_name}")


def add_item_to_cart(
    customer_name: str,
    product_id: int,
    quantity: int = 1
) -> Dict[str, Any]:
    """Add a product to the customer's cart."""
    payload = {
        "customer_name": customer_name,
        "product_id": product_id,
        "quantity": quantity
    }

    return _make_request("POST", "/cart/items", json=payload)


def remove_cart_item(item_id: int) -> Dict[str, Any]:
    """Remove a specific item from the customer's cart."""
    return _make_request("DELETE", f"/cart/items/{item_id}")


def clear_customer_cart(customer_name: str) -> Dict[str, Any]:
    """Remove all items from a customer's cart."""
    return _make_request("DELETE", f"/cart/{customer_name}")


def checkout_cart(
    customer_name: str,
    shipping_address: str
) -> Dict[str, Any]:
    """Checkout the customer's cart using the shipping address."""
    payload = {
        "customer_name": customer_name,
        "shipping_address": shipping_address
    }

    return _make_request("POST", "/orders/checkout", json=payload)


def track_order(order_id: int) -> Dict[str, Any]:
    """Retrieve an order's details and current status."""
    return _make_request("GET", f"/orders/{order_id}")


def cancel_order(order_id: int) -> Dict[str, Any]:
    """Cancel an order and restore its products to stock."""
    return _make_request("PUT", f"/orders/{order_id}/cancel")
