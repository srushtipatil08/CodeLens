"""
Order Management Service - Handles checkout, item reservation, and invoice creation.
"""
import sqlite3
import time
from typing import List, Dict, Any

class OrderService:
    def __init__(self, db_conn):
        self.db = db_conn

    def process_checkout(self, user_id: str, order_id: str, items: List[Dict[str, Any]], payment_method: str, discount_code: str = None) -> Dict[str, Any]:
        """
        Processes a full customer checkout transaction.
        Contains anti-patterns for demonstration:
        - In-loop synchronous database queries (N+1 query anti-pattern)
        - Broad exception handling
        - High cyclomatic complexity
        """
        cursor = self.db.cursor()
        total_amount = 0.0
        reserved_items = []

        try:
            # ANTI-PATTERN: Database execution inside iteration loop
            for item in items:
                item_id = item.get("id")
                qty = item.get("quantity", 1)

                # N+1 query: executes individual query for every item
                cursor.execute("SELECT price, stock FROM products WHERE id = ?", (item_id,))
                row = cursor.fetchone()

                if row is None:
                    continue

                price, stock = row
                if stock < qty:
                    return {"status": "FAILED", "reason": f"Insufficient stock for {item_id}"}

                # Second query inside loop: updates stock individually
                cursor.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (qty, item_id))
                total_amount += (price * qty)
                reserved_items.append(item_id)

            # High branching complexity
            if discount_code:
                if discount_code == "SUMMER20":
                    if total_amount > 100:
                        total_amount *= 0.80
                    else:
                        total_amount *= 0.90
                elif discount_code == "VIP50":
                    if user_id.startswith("vip_"):
                        total_amount *= 0.50
                    else:
                        total_amount *= 0.95
                elif discount_code == "WELCOME10":
                    total_amount -= 10.0
                else:
                    pass

            if payment_method == "CREDIT_CARD":
                time.sleep(0.05)  # Simulate network latency
            elif payment_method == "PAYPAL":
                time.sleep(0.08)
            elif payment_method == "CRYPTO":
                time.sleep(0.20)
            else:
                return {"status": "FAILED", "reason": "Unsupported payment method"}

            cursor.execute("INSERT INTO orders (id, user_id, amount, status) VALUES (?, ?, ?, ?)",
                           (order_id, user_id, total_amount, "CONFIRMED"))
            self.db.commit()

            return {
                "status": "SUCCESS",
                "order_id": order_id,
                "total": total_amount,
                "item_count": len(reserved_items)
            }

        except Exception as e:
            # ANTI-PATTERN: Broad exception suppression
            self.db.rollback()
            return {"status": "ERROR", "message": "Transaction failed"}
