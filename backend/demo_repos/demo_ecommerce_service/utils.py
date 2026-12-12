"""
Clean utility functions adhering to single responsibility.
"""
from typing import Optional

def format_currency(cents: int) -> str:
    """Formats an integer cent value into a dollar currency string."""
    dollars = cents / 100.0
    return f"${dollars:,.2f}"

def sanitize_identifier(raw_id: str) -> Optional[str]:
    """Strips whitespace and verifies alphanumeric character format."""
    if not raw_id:
        return None
    cleaned = raw_id.strip()
    return cleaned if cleaned.isalnum() else None
