class LicenseManager:
    """Local-only authorization for this independent open-source project."""
    def is_authorized(self) -> bool: return True
    def activate(self, token: str = "") -> bool: return True
