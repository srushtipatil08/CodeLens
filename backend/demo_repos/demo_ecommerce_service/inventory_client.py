"""
Inventory Supplier Integration Client.
"""
import requests
import json
from typing import List, Dict

class InventoryClient:
    def __init__(self, base_url: str):
        self.base_url = base_url

    def sync_supplier_stock(self, product_ids: List[str]) -> Dict[str, int]:
        """
        ANTI-PATTERN: Synchronous HTTP requests in iteration loop.
        Blocks thread pool during remote latency spikes.
        """
        stock_map = {}
        for pid in product_ids:
            # Synchronous HTTP GET inside loop
            url = f"{self.base_url}/items/{pid}/availability"
            try:
                resp = requests.get(url, timeout=5)
                if resp.status_code == 200:
                    data = resp.json()
                    stock_map[pid] = data.get("available_count", 0)
            except Exception:
                stock_map[pid] = 0

        return stock_map
