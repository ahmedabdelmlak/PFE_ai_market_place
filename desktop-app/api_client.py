"""
API client for communicating with the AI Market backend.
Handles authentication, session management, and model data fetching.
"""

import requests
from typing import Optional, List, Dict, Any, Tuple
from config import API_BASE_URL

# Friendly error messages for common HTTP codes
_HTTP_ERRORS = {
    400: "Invalid request. Please check your input.",
    401: "Session expired. Please sign in again.",
    403: "Access denied. Your account may be deactivated.",
    404: "Resource not found. It may have been removed.",
    408: "Request timed out. Please try again.",
    429: "Too many requests. Please wait a moment and retry.",
    500: "Server error. Please try again later.",
    502: "Server is temporarily unavailable.",
    503: "Service under maintenance. Please try again later.",
}


def _friendly_error(resp: requests.Response, fallback: str = "Something went wrong") -> str:
    """Extract a user-friendly error message from an HTTP response."""
    if resp.status_code in _HTTP_ERRORS:
        # try to get detail from JSON body first
        try:
            detail = resp.json().get("detail")
            if detail and isinstance(detail, str):
                return detail
        except Exception:
            pass
        return _HTTP_ERRORS[resp.status_code]
    try:
        return resp.json().get("detail", fallback)
    except Exception:
        return fallback


class APIClient:
    """Handles all communication with the AI Market backend."""

    def __init__(self):
        self.base_url = API_BASE_URL
        self.token: Optional[str] = None
        self.user: Optional[Dict[str, Any]] = None
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        self.session.timeout = 20

    def _auth_headers(self) -> dict:
        h = {"Content-Type": "application/json"}
        if self.token:
            h["Authorization"] = f"Bearer {self.token}"
        return h

    def login(self, email: str, password: str) -> Tuple[bool, str]:
        """Authenticate with email/password. Returns (success, message)."""
        try:
            resp = self.session.post(
                f"{self.base_url}/auth/login",
                json={"email": email, "password": password},
                headers={"Content-Type": "application/json"},
                timeout=20,
            )
            if resp.status_code == 200:
                data = resp.json()
                self.token = data.get("access_token")
                self.user = data.get("user")
                self.session.headers.update({"Authorization": f"Bearer {self.token}"})
                return True, "Welcome back!"

            # Specific login errors
            if resp.status_code == 401:
                return False, "Incorrect email or password. Please try again."
            if resp.status_code == 403:
                return False, "Your account has been deactivated. Contact support."
            if resp.status_code == 422:
                return False, "Invalid email format. Please check and try again."

            return False, _friendly_error(resp, "Login failed. Please try again.")

        except requests.ConnectionError:
            return False, "Unable to connect to the server.\nPlease check your internet connection and ensure the server is running."
        except requests.Timeout:
            return False, "Connection timed out.\nThe server took too long to respond. Please try again."
        except requests.RequestException as e:
            return False, f"Network error: {str(e)}"
        except Exception:
            return False, "An unexpected error occurred. Please restart the app."

    def logout(self):
        """Clear authentication state."""
        self.token = None
        self.user = None
        self.session.headers.pop("Authorization", None)

    def is_authenticated(self) -> bool:
        return self.token is not None

    def get_my_models(self) -> Tuple[bool, Any]:
        """Fetch the user's purchased models with docker info."""
        try:
            resp = self.session.get(
                f"{self.base_url}/payments/my-models",
                headers=self._auth_headers(),
                timeout=20,
            )
            if resp.status_code == 200:
                return True, resp.json()
            if resp.status_code == 401:
                self.logout()
                return False, "Your session has expired. Please sign in again."
            return False, _friendly_error(resp, "Could not load your models.")

        except requests.ConnectionError:
            return False, "Unable to connect to the server.\nCheck your internet connection."
        except requests.Timeout:
            return False, "Request timed out while loading models.\nPlease try again."
        except Exception:
            return False, "Failed to load models. Please try again."

    def get_user_info(self) -> Optional[Dict]:
        return self.user

    def get_user_display_name(self) -> str:
        if self.user:
            return self.user.get("username") or self.user.get("email", "").split("@")[0] or "User"
        return "User"
