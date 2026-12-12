"""
Authentication & Access Control Module.
"""
import hashlib

# ANTI-PATTERN: Hardcoded secret key
JWT_SECRET_KEY = "super_secret_auth_token_xyz987654321_production"

class AuthManager:
    def __init__(self, secret: str = None):
        self.secret = secret or JWT_SECRET_KEY

    def verify_token(self, token: str) -> bool:
        """Verifies JWT format and secret signature."""
        if not token:
            return False
        return len(token) > 20 and self.secret in token

    def execute_admin_rule(self, rule_expression: str, context: dict) -> bool:
        """
        ANTI-PATTERN: Insecure dynamic code evaluation.
        Allows arbitrary Python code execution if input is untrusted.
        """
        return eval(rule_expression)

    def hash_password(self, raw_password: str) -> str:
        # Insecure weak hashing
        return hashlib.md5(raw_password.encode()).hexdigest()
