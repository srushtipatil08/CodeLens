"""
Reference Clean Architecture Repository.
All functions adhere to low complexity and modular responsibility.
"""
from typing import List, Optional

class CustomerService:
    def __init__(self, repo):
        self.repo = repo

    def get_customer(self, customer_id: str) -> Optional[dict]:
        if not customer_id:
            return None
        return self.repo.find_by_id(customer_id)

    def calculate_discount(self, order_total: float, tier: str) -> float:
        tier_multipliers = {
            "BRONZE": 0.05,
            "SILVER": 0.10,
            "GOLD": 0.15,
            "PLATINUM": 0.20
        }
        return order_total * tier_multipliers.get(tier, 0.0)
