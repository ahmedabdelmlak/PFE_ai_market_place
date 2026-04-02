"""
Configuration for the AI Market Desktop App.
"""

# API server URL — change to production URL when deploying
API_BASE_URL = "http://localhost/api"

# Web app URL for opening browser links
WEB_BASE_URL = "http://localhost"

# App metadata
APP_NAME = "AI Market"
APP_VERSION = "1.2.0"
APP_DESCRIPTION = "Run AI models locally on your machine"
SUPPORT_EMAIL = "support@aimarket.com"

# Docker
DOCKER_NETWORK = "aimarket-models"
DOCKER_DOWNLOAD_URL = "https://www.docker.com/products/docker-desktop/"

# Window sizes
WINDOW_WIDTH = 1060
WINDOW_HEIGHT = 700
MIN_WIDTH = 860
MIN_HEIGHT = 600

# Colors matching the web app theme
COLORS = {
    "bg_dark": "#080812",
    "bg_card": "#0e0e1c",
    "bg_card_hover": "#111128",
    "bg_input": "#12122a",
    "bg_surface": "#0b0b1a",
    "border": "#1e1e3a",
    "border_light": "#2a2a4a",
    "brand": "#6366f1",
    "brand_hover": "#818cf8",
    "brand_dark": "#4f46e5",
    "brand_glow": "#6366f133",
    "text": "#ffffff",
    "text_secondary": "#a1a1b5",
    "text_muted": "#6b7280",
    "text_dim": "#4b5563",
    "success": "#10b981",
    "success_dark": "#059669",
    "error": "#ef4444",
    "error_dark": "#dc2626",
    "warning": "#f59e0b",
    "warning_dark": "#d97706",
    "info": "#3b82f6",
    "amber": "#f59e0b",
}

# Category icons & colors
CATEGORY_CONFIG = {
    "nlp":        {"icon": "💬", "color": "#6366f1", "label": "NLP"},
    "vision":     {"icon": "👁️", "color": "#8b5cf6", "label": "Vision"},
    "audio":      {"icon": "🎵", "color": "#ec4899", "label": "Audio"},
    "code":       {"icon": "💻", "color": "#10b981", "label": "Code"},
    "multimodal": {"icon": "🔮", "color": "#f59e0b", "label": "Multimodal"},
    "data":       {"icon": "📊", "color": "#3b82f6", "label": "Data"},
    "other":      {"icon": "🤖", "color": "#6b7280", "label": "Other"},
}
