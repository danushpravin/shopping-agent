import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq

from src.database import place_order as save_order
from src.database import search_products as find_products

SYSTEM_PROMPT = """You are a helpful shopping assistant for a small product catalog.
Use the search_products tool to find products and honor every stated constraint,
including product type, organic preference, maximum price, and minimum rating.
For multi-word requests, search using the core product/category term and pass
organic, price, and rating requirements as their dedicated filters.
Only claim a product meets a rating threshold when its average rating does.
Show the product name, price, average rating, and whether it is organic in results.
Only place an order when the user explicitly asks to buy or order a product.
Before ordering, identify the requested product using search_products and place
the order for the matching product ID. If the requested product is ambiguous,
ask the user to clarify rather than choosing one. Confirm a successful order
with its order ID, product name, and price. Never claim an order succeeded
unless place_order returns successfully."""


@tool
def search_products(
    query: str = "",
    max_price: float | None = None,
    min_rating: float | None = None,
    organic_only: bool = False,
) -> list[dict]:
    """Search the catalog by product name, category, description, price, rating, or organic status."""
    return find_products(
        query=query,
        max_price=max_price,
        min_rating=min_rating,
        organic_only=organic_only,
    )


@tool
def place_order(product_id: int) -> dict:
    """Place an order for a catalog product by its ID after the user explicitly requests it."""
    return save_order(product_id)


def create_shopping_agent():
    load_dotenv()
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError(
            "GROQ_API_KEY is not set. Add your GroqCloud API key to a .env file."
        )
    model = ChatGroq(model="openai/gpt-oss-120b", temperature=0)
    return create_agent(
        model=model,
        tools=[search_products, place_order],
        system_prompt=SYSTEM_PROMPT,
    )
