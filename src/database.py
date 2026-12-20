import sqlite3
from typing import Any

from src.setup_db import DB_PATH, create_database


def initialize_database() -> None:
    create_database()


def search_products(
    query: str = "",
    max_price: float | None = None,
    min_rating: float | None = None,
    organic_only: bool = False,
    limit: int = 20,
) -> list[dict[str, Any]]:
    conditions = []
    parameters: list[Any] = []

    if query.strip():
        conditions.append(
            """(
                LOWER(p.name) LIKE ? OR LOWER(p.category) LIKE ?
                OR (
                    LOWER(p.description) LIKE ?
                    AND NOT EXISTS (
                        SELECT 1 FROM products direct_match
                        WHERE LOWER(direct_match.name) LIKE ?
                           OR LOWER(direct_match.category) LIKE ?
                    )
                )
            )"""
        )
        term = f"%{query.strip().lower()}%"
        parameters.extend((term, term, term, term, term))
    if max_price is not None:
        conditions.append("p.price <= ?")
        parameters.append(max_price)
    if min_rating is not None:
        conditions.append(
            "COALESCE((SELECT AVG(r.rating) FROM reviews r WHERE r.product_id = p.id), 0) >= ?"
        )
        parameters.append(min_rating)
    if organic_only:
        conditions.append("p.is_organic = 1")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    parameters.append(max(1, min(limit, 50)))
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            f"""
            SELECT p.id AS product_id, p.name, p.category, p.price, p.description,
                   p.is_organic,
                   COALESCE(ROUND(AVG(r.rating), 2), 0) AS average_rating,
                   COUNT(r.id) AS review_count
            FROM products p
            LEFT JOIN reviews r ON r.product_id = p.id
            {where_clause}
            GROUP BY p.id
            ORDER BY average_rating DESC, p.price ASC
            LIMIT ?
            """,
            parameters,
        ).fetchall()
    return [
        {
            **dict(row),
            "is_organic": bool(row["is_organic"]),
        }
        for row in rows
    ]


def place_order(product_id: int) -> dict[str, Any]:
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        product = connection.execute(
            "SELECT id, name, price FROM products WHERE id = ?", (product_id,)
        ).fetchone()
        if product is None:
            raise ValueError(f"No product found with ID {product_id}.")
        cursor = connection.execute(
            "INSERT INTO orders (product_id, product_name, price) VALUES (?, ?, ?)",
            (product["id"], product["name"], product["price"]),
        )
        order_id = cursor.lastrowid
    return {
        "order_id": order_id,
        "product_id": product["id"],
        "product_name": product["name"],
        "price": product["price"],
    }
