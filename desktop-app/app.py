"""
AI Market Desktop App — Full GUI Application
Login → Dashboard (purchased models) → Download → Run
Professional dark UI with comprehensive error handling.
"""

import os
import threading
import webbrowser
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk

from config import (
    COLORS, APP_NAME, APP_VERSION, CATEGORY_CONFIG,
    WEB_BASE_URL, WINDOW_WIDTH, WINDOW_HEIGHT, MIN_WIDTH, MIN_HEIGHT,
)
from api_client import APIClient
from docker_manager import (
    is_docker_installed, is_docker_running,
    image_exists, pull_image, run_model_container,
    get_image_size, remove_image,
)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AIMarketApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(fg_color=COLORS["bg_dark"])

        # Center on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth() - WINDOW_WIDTH) // 2
        y = (self.winfo_screenheight() - WINDOW_HEIGHT) // 2
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x}+{y}")

        self.api = APIClient()
        self.models = []
        self.output_dir = os.path.join(os.path.expanduser("~"), "AIMarket", "output")
        os.makedirs(self.output_dir, exist_ok=True)

        # Container for page switching
        self.container = ctk.CTkFrame(self, fg_color=COLORS["bg_dark"])
        self.container.pack(fill="both", expand=True)

        self.show_login()

    # ══════════════════════════════════════════════════════════
    #  UTILITY HELPERS
    # ══════════════════════════════════════════════════════════
    def _clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def _open_web(self, path: str = ""):
        """Open a web URL in the default browser."""
        url = f"{WEB_BASE_URL}{path}" if path.startswith("/") else WEB_BASE_URL
        webbrowser.open(url)

    def _make_topbar(self, left_widget_fn=None, right_widget_fn=None):
        """Create a consistent top bar across pages."""
        topbar = ctk.CTkFrame(self.container, fg_color=COLORS["bg_card"], height=54, corner_radius=0)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        if left_widget_fn:
            left_widget_fn(topbar)
        else:
            ctk.CTkLabel(
                topbar, text=f"  {APP_NAME}",
                font=ctk.CTkFont(size=15, weight="bold"), text_color=COLORS["text"]
            ).pack(side="left", padx=16)

        if right_widget_fn:
            right_widget_fn(topbar)

        # Separator line
        ctk.CTkFrame(self.container, fg_color=COLORS["border"], height=1).pack(fill="x")
        return topbar

    def _make_toast(self, message: str, color: str = None, duration: int = 3000):
        """Show a brief floating toast notification at the bottom."""
        color = color or COLORS["success"]
        toast = ctk.CTkFrame(self, fg_color=color, corner_radius=10)
        toast.place(relx=0.5, rely=0.95, anchor="center")
        ctk.CTkLabel(
            toast, text=f"  {message}  ", font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffffff",
        ).pack(padx=14, pady=8)
        self.after(duration, toast.destroy)

    # ══════════════════════════════════════════════════════════
    #  LOGIN PAGE
    # ══════════════════════════════════════════════════════════
    def show_login(self):
        self._clear()
        self.title(f"{APP_NAME} — Sign In")

        outer = ctk.CTkFrame(self.container, fg_color="transparent")
        outer.place(relx=0.5, rely=0.5, anchor="center")

        # Brand header
        ctk.CTkLabel(
            outer, text="🤖",
            font=ctk.CTkFont(size=52)
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            outer, text=APP_NAME,
            font=ctk.CTkFont(size=30, weight="bold"), text_color=COLORS["text"]
        ).pack(pady=(0, 2))
        ctk.CTkLabel(
            outer, text="Sign in to access your purchased AI models",
            font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
        ).pack(pady=(0, 20))

        # Login card
        card = ctk.CTkFrame(
            outer, fg_color=COLORS["bg_card"], corner_radius=18,
            border_width=1, border_color=COLORS["border"]
        )
        card.pack(padx=10)
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(padx=40, pady=32)

        # Email
        ctk.CTkLabel(inner, text="Email", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(0, 5))
        self.email_entry = ctk.CTkEntry(
            inner, width=340, height=44, corner_radius=12,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            text_color=COLORS["text"], placeholder_text="you@example.com",
            font=ctk.CTkFont(size=13),
        )
        self.email_entry.pack(pady=(0, 14))

        # Password
        ctk.CTkLabel(inner, text="Password", font=ctk.CTkFont(size=12, weight="bold"), text_color=COLORS["text_secondary"], anchor="w").pack(fill="x", pady=(0, 5))
        self.pass_entry = ctk.CTkEntry(
            inner, width=340, height=44, corner_radius=12, show="•",
            fg_color=COLORS["bg_input"], border_color=COLORS["border"],
            text_color=COLORS["text"], placeholder_text="••••••••",
            font=ctk.CTkFont(size=13),
        )
        self.pass_entry.pack(pady=(0, 6))

        # Error label
        self.login_error = ctk.CTkLabel(
            inner, text="", font=ctk.CTkFont(size=11),
            text_color=COLORS["error"], wraplength=320, justify="center"
        )
        self.login_error.pack(pady=(2, 4))

        # Sign in button
        self.login_btn = ctk.CTkButton(
            inner, text="Sign In", font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"],
            corner_radius=12, height=46, width=340,
            command=self._do_login,
        )
        self.login_btn.pack(pady=(4, 10))

        # Separator
        sep_frame = ctk.CTkFrame(inner, fg_color="transparent")
        sep_frame.pack(fill="x", pady=(2, 10))
        ctk.CTkFrame(sep_frame, fg_color=COLORS["border"], height=1).pack(fill="x", side="left", expand=True, pady=8)
        ctk.CTkLabel(sep_frame, text="  or  ", font=ctk.CTkFont(size=11), text_color=COLORS["text_dim"]).pack(side="left")
        ctk.CTkFrame(sep_frame, fg_color=COLORS["border"], height=1).pack(fill="x", side="left", expand=True, pady=8)

        # Register / explore links
        link_frame = ctk.CTkFrame(inner, fg_color="transparent")
        link_frame.pack()
        ctk.CTkButton(
            link_frame, text="Create an account", font=ctk.CTkFont(size=12),
            fg_color="transparent", hover_color=COLORS["bg_input"],
            text_color=COLORS["brand_hover"], height=30,
            command=lambda: self._open_web("/auth/register"),
        ).pack(side="left", padx=4)
        ctk.CTkLabel(link_frame, text="·", text_color=COLORS["text_dim"]).pack(side="left")
        ctk.CTkButton(
            link_frame, text="Explore models", font=ctk.CTkFont(size=12),
            fg_color="transparent", hover_color=COLORS["bg_input"],
            text_color=COLORS["brand_hover"], height=30,
            command=lambda: self._open_web("/marketplace"),
        ).pack(side="left", padx=4)

        # Version
        ctk.CTkLabel(
            outer, text=f"v{APP_VERSION}",
            font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"]
        ).pack(pady=(14, 0))

        # Key bindings
        self.pass_entry.bind("<Return>", lambda e: self._do_login())
        self.email_entry.bind("<Return>", lambda e: self.pass_entry.focus())
        self.after(100, self.email_entry.focus)

    def _do_login(self):
        email = self.email_entry.get().strip()
        password = self.pass_entry.get().strip()

        if not email:
            self.login_error.configure(text="Please enter your email address")
            self.email_entry.focus()
            return
        if not password:
            self.login_error.configure(text="Please enter your password")
            self.pass_entry.focus()
            return

        self.login_btn.configure(state="disabled", text="Signing in...")
        self.login_error.configure(text="")

        def task():
            ok, msg = self.api.login(email, password)
            self.after(0, lambda: self._login_done(ok, msg))

        threading.Thread(target=task, daemon=True).start()

    def _login_done(self, ok, msg):
        if ok:
            self.show_dashboard()
        else:
            self.login_btn.configure(state="normal", text="Sign In")
            self.login_error.configure(text=msg)

    # ══════════════════════════════════════════════════════════
    #  DASHBOARD PAGE
    # ══════════════════════════════════════════════════════════
    def show_dashboard(self):
        self._clear()
        self.title(f"{APP_NAME} — My Models")

        user_name = self.api.get_user_display_name()

        # Top bar
        def left_bar(topbar):
            ctk.CTkLabel(
                topbar, text=f"  {APP_NAME}",
                font=ctk.CTkFont(size=15, weight="bold"), text_color=COLORS["text"]
            ).pack(side="left", padx=16)

        def right_bar(topbar):
            right = ctk.CTkFrame(topbar, fg_color="transparent")
            right.pack(side="right", padx=14)

            # Explore models on web
            ctk.CTkButton(
                right, text="🌐 Explore Models", width=130, height=30, corner_radius=8,
                fg_color=COLORS["brand_dark"], hover_color=COLORS["brand"],
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda: self._open_web("/marketplace"),
            ).pack(side="left", padx=(0, 8))

            # User info
            ctk.CTkLabel(
                right, text=f"👤 {user_name}",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]
            ).pack(side="left", padx=(0, 8))

            ctk.CTkButton(
                right, text="Sign Out", width=72, height=28, corner_radius=8,
                fg_color="transparent", hover_color=COLORS["bg_input"],
                border_width=1, border_color=COLORS["border"],
                text_color=COLORS["text_muted"], font=ctk.CTkFont(size=11),
                command=self._logout,
            ).pack(side="left")

        self._make_topbar(left_bar, right_bar)

        # Sub-header
        header = ctk.CTkFrame(self.container, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(18, 0))

        left_h = ctk.CTkFrame(header, fg_color="transparent")
        left_h.pack(side="left")
        ctk.CTkLabel(left_h, text="My Models", font=ctk.CTkFont(size=22, weight="bold"), text_color=COLORS["text"]).pack(side="left")

        right_h = ctk.CTkFrame(header, fg_color="transparent")
        right_h.pack(side="right")

        # Docker status badge
        docker_ok = is_docker_installed() and is_docker_running()
        status_color = COLORS["success"] if docker_ok else COLORS["error"]
        status_text = "Docker Ready" if docker_ok else "Docker Offline"
        status_badge = ctk.CTkFrame(right_h, fg_color=f"{status_color}15", corner_radius=8)
        status_badge.pack(side="left", padx=(0, 10))
        ctk.CTkLabel(
            status_badge, text=f"  ●  {status_text}  ",
            font=ctk.CTkFont(size=11, weight="bold"), text_color=status_color
        ).pack(padx=8, pady=4)

        ctk.CTkButton(
            right_h, text="⟳  Refresh", width=90, height=32, corner_radius=8,
            fg_color=COLORS["bg_input"], hover_color=COLORS["border"],
            border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], font=ctk.CTkFont(size=12),
            command=self._refresh_models,
        ).pack(side="left")

        # Scrollable model list area
        self.models_frame = ctk.CTkScrollableFrame(
            self.container, fg_color="transparent",
            scrollbar_button_color=COLORS["border"],
            scrollbar_button_hover_color=COLORS["text_muted"],
        )
        self.models_frame.pack(fill="both", expand=True, padx=28, pady=14)

        # Loading state
        self.loading_label = ctk.CTkLabel(
            self.models_frame, text="Loading your models...",
            font=ctk.CTkFont(size=14), text_color=COLORS["text_muted"]
        )
        self.loading_label.pack(pady=60)

        self._refresh_models()

    def _refresh_models(self):
        def task():
            ok, data = self.api.get_my_models()
            self.after(0, lambda: self._render_models(ok, data))
        threading.Thread(target=task, daemon=True).start()

    def _render_models(self, ok, data):
        for w in self.models_frame.winfo_children():
            w.destroy()

        if not ok:
            self._show_error_state(self.models_frame, str(data), retry_fn=self._refresh_models)
            return

        self.models = data if isinstance(data, list) else []

        if not self.models:
            self._show_empty_state()
            return

        # Summary bar
        downloaded = sum(1 for m in self.models if m.get("docker_image_tag") and image_exists(m["docker_image_tag"]))
        summary = ctk.CTkFrame(self.models_frame, fg_color=COLORS["bg_surface"], corner_radius=12)
        summary.pack(fill="x", pady=(0, 12))
        ctk.CTkLabel(
            summary,
            text=f"  📦 {len(self.models)} model{'s' if len(self.models) != 1 else ''}  ·  ⬇ {downloaded} downloaded  ·  📂 Output: ~/AIMarket/output",
            font=ctk.CTkFont(size=11), text_color=COLORS["text_muted"]
        ).pack(padx=14, pady=8)

        for model in self.models:
            self._create_model_card(model)

    def _show_empty_state(self):
        """Show a friendly empty state with a link to marketplace."""
        empty = ctk.CTkFrame(self.models_frame, fg_color="transparent")
        empty.pack(pady=50)
        ctk.CTkLabel(empty, text="📦", font=ctk.CTkFont(size=52)).pack()
        ctk.CTkLabel(
            empty, text="No models yet",
            font=ctk.CTkFont(size=20, weight="bold"), text_color=COLORS["text"]
        ).pack(pady=(10, 4))
        ctk.CTkLabel(
            empty, text="Purchase AI models on the marketplace to get started.",
            font=ctk.CTkFont(size=13), text_color=COLORS["text_muted"]
        ).pack(pady=(0, 18))
        ctk.CTkButton(
            empty, text="🌐  Browse Marketplace", height=42, width=220, corner_radius=12,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"],
            command=lambda: self._open_web("/marketplace"),
        ).pack()

    def _show_error_state(self, parent, message: str, retry_fn=None):
        """Show a friendly error state with optional retry."""
        err = ctk.CTkFrame(parent, fg_color="transparent")
        err.pack(pady=50)
        ctk.CTkLabel(err, text="⚠️", font=ctk.CTkFont(size=44)).pack()
        ctk.CTkLabel(
            err, text="Something went wrong",
            font=ctk.CTkFont(size=18, weight="bold"), text_color=COLORS["text"]
        ).pack(pady=(10, 6))
        ctk.CTkLabel(
            err, text=message, font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"], wraplength=400, justify="center"
        ).pack(pady=(0, 16))
        if retry_fn:
            ctk.CTkButton(
                err, text="⟳  Try Again", height=36, width=130, corner_radius=10,
                font=ctk.CTkFont(size=13, weight="bold"),
                fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"],
                command=retry_fn,
            ).pack()

    def _create_model_card(self, model: dict):
        cat = model.get("category", "other")
        cat_cfg = CATEGORY_CONFIG.get(cat, CATEGORY_CONFIG["other"])

        card = ctk.CTkFrame(
            self.models_frame, fg_color=COLORS["bg_card"], corner_radius=14,
            border_width=1, border_color=COLORS["border"],
        )
        card.pack(fill="x", pady=5)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="x", padx=18, pady=14)

        # Left: info
        left = ctk.CTkFrame(inner, fg_color="transparent")
        left.pack(side="left", fill="x", expand=True)

        # Title row: icon + name + version + category badge
        title_row = ctk.CTkFrame(left, fg_color="transparent")
        title_row.pack(anchor="w")

        ctk.CTkLabel(title_row, text=cat_cfg["icon"], font=ctk.CTkFont(size=22)).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            title_row, text=model["name"],
            font=ctk.CTkFont(size=16, weight="bold"), text_color=COLORS["text"]
        ).pack(side="left")
        ctk.CTkLabel(
            title_row, text=f"v{model.get('version', '1.0')}",
            font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"]
        ).pack(side="left", padx=(8, 6))

        # Category badge
        cat_badge = ctk.CTkFrame(title_row, fg_color=f"{cat_cfg['color']}20", corner_radius=6)
        cat_badge.pack(side="left", padx=2)
        ctk.CTkLabel(
            cat_badge, text=f" {cat_cfg['label']} ",
            font=ctk.CTkFont(size=9, weight="bold"), text_color=cat_cfg["color"]
        ).pack(padx=6, pady=2)

        # Description
        desc = model.get("short_description", "")
        if desc:
            ctk.CTkLabel(
                left, text=desc, font=ctk.CTkFont(size=12),
                text_color=COLORS["text_secondary"], anchor="w", wraplength=420
            ).pack(anchor="w", pady=(4, 0))

        # I/O types + image size
        in_types = ", ".join(model.get("input_types", [])) or "text"
        out_types = ", ".join(model.get("output_types", [])) or "text"
        meta_parts = [f"Input: {in_types}", f"Output: {out_types}"]

        image_tag = model.get("docker_image_tag")
        has_image = image_tag and image_exists(image_tag)
        if has_image:
            size = get_image_size(image_tag)
            if size:
                meta_parts.append(f"Size: {size}")

        ctk.CTkLabel(
            left, text="  ·  ".join(meta_parts),
            font=ctk.CTkFont(size=10), text_color=COLORS["text_dim"]
        ).pack(anchor="w", pady=(4, 0))

        # Right: actions
        right = ctk.CTkFrame(inner, fg_color="transparent")
        right.pack(side="right", padx=(15, 0))

        if not image_tag:
            ctk.CTkLabel(
                right, text="Image unavailable",
                font=ctk.CTkFont(size=11), text_color=COLORS["text_dim"]
            ).pack(pady=4)
        elif has_image:
            ctk.CTkButton(
                right, text="▶  Run", font=ctk.CTkFont(size=13, weight="bold"),
                fg_color=COLORS["success"], hover_color=COLORS["success_dark"],
                corner_radius=10, height=38, width=115,
                command=lambda m=model: self._show_run_panel(m),
            ).pack(pady=2)
            btn_row = ctk.CTkFrame(right, fg_color="transparent")
            btn_row.pack(pady=2)
            ctk.CTkButton(
                btn_row, text="⟳ Update", font=ctk.CTkFont(size=10),
                fg_color=COLORS["bg_input"], hover_color=COLORS["border"],
                corner_radius=6, height=26, width=55,
                command=lambda m=model: self._download_model(m),
            ).pack(side="left", padx=1)
            ctk.CTkButton(
                btn_row, text="🗑", font=ctk.CTkFont(size=10),
                fg_color=COLORS["bg_input"], hover_color=COLORS["error_dark"],
                corner_radius=6, height=26, width=32,
                command=lambda m=model: self._remove_model(m),
            ).pack(side="left", padx=1)
        else:
            ctk.CTkButton(
                right, text="⬇  Download", font=ctk.CTkFont(size=13, weight="bold"),
                fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"],
                corner_radius=10, height=38, width=130,
                command=lambda m=model: self._download_model(m),
            ).pack(pady=2)

        # View on web link
        slug = model.get("slug")
        if slug:
            ctk.CTkButton(
                right, text="View on web ↗", font=ctk.CTkFont(size=10),
                fg_color="transparent", hover_color=COLORS["bg_input"],
                text_color=COLORS["brand_hover"], height=22, width=90,
                command=lambda s=slug: self._open_web(f"/marketplace/{s}"),
            ).pack(pady=(2, 0))

    def _download_model(self, model: dict):
        image_tag = model.get("docker_image_tag")
        if not image_tag:
            self._make_toast("No Docker image available for this model.", COLORS["warning"])
            return

        # Verify Docker is running before download
        if not is_docker_running():
            self._make_toast("Docker is not running. Please start Docker Desktop.", COLORS["error"])
            return

        # Download dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Downloading Model")
        dialog.geometry("440x200")
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self)
        dialog.grab_set()

        # Center on parent
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 440) // 2
        y = self.winfo_y() + (self.winfo_height() - 200) // 2
        dialog.geometry(f"440x200+{x}+{y}")

        card = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            card, text=f"⬇  Downloading: {model['name']}",
            font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]
        ).pack(pady=(22, 5))

        status_label = ctk.CTkLabel(
            card, text="Pulling image from registry...",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]
        )
        status_label.pack(pady=(0, 12))

        pbar = ctk.CTkProgressBar(card, width=340, height=8, progress_color=COLORS["brand"], fg_color=COLORS["bg_input"], corner_radius=4)
        pbar.pack(pady=(0, 10))
        pbar.configure(mode="indeterminate")
        pbar.start()

        close_btn = ctk.CTkButton(
            card, text="", font=ctk.CTkFont(size=11),
            fg_color="transparent", hover_color=COLORS["bg_input"],
            text_color=COLORS["text_muted"], corner_radius=8, height=28, width=80,
        )

        def task():
            ok, msg = pull_image(image_tag)
            def done():
                pbar.stop()
                if ok:
                    status_label.configure(text="✓  Download complete!", text_color=COLORS["success"])
                    pbar.configure(mode="determinate")
                    pbar.set(1.0)
                    close_btn.configure(text="Close", command=dialog.destroy)
                    close_btn.pack(pady=(0, 8))
                    self.after(2500, lambda: dialog.destroy() if dialog.winfo_exists() else None)
                else:
                    status_label.configure(text=f"✗  {msg}", text_color=COLORS["error"])
                    close_btn.configure(text="Close", command=dialog.destroy)
                    close_btn.pack(pady=(0, 8))
                self.after(300, self._refresh_models)
            self.after(0, done)

        threading.Thread(target=task, daemon=True).start()

    def _remove_model(self, model: dict):
        image_tag = model.get("docker_image_tag")
        if not image_tag:
            return

        # Confirmation dialog
        dialog = ctk.CTkToplevel(self)
        dialog.title("Remove Model")
        dialog.geometry("400x190")
        dialog.resizable(False, False)
        dialog.configure(fg_color=COLORS["bg_dark"])
        dialog.transient(self)
        dialog.grab_set()

        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 400) // 2
        y = self.winfo_y() + (self.winfo_height() - 190) // 2
        dialog.geometry(f"400x190+{x}+{y}")

        card = ctk.CTkFrame(dialog, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        card.pack(fill="both", expand=True, padx=16, pady=16)

        ctk.CTkLabel(
            card, text=f"Remove {model['name']}?",
            font=ctk.CTkFont(size=15, weight="bold"), text_color=COLORS["text"]
        ).pack(pady=(20, 6))
        ctk.CTkLabel(
            card, text="The Docker image will be deleted from your machine.\nYou can re-download it anytime.",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"], justify="center"
        ).pack(pady=(0, 16))

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack()

        ctk.CTkButton(
            btn_row, text="Cancel", width=100, height=34, corner_radius=10,
            fg_color=COLORS["bg_input"], hover_color=COLORS["border"],
            text_color=COLORS["text_secondary"], font=ctk.CTkFont(size=12),
            command=dialog.destroy,
        ).pack(side="left", padx=4)

        def do_remove():
            dialog.destroy()
            ok, msg = remove_image(image_tag)
            if ok:
                self._make_toast(f"{model['name']} removed.", COLORS["success"])
            else:
                self._make_toast(msg, COLORS["error"])
            self._refresh_models()

        ctk.CTkButton(
            btn_row, text="Remove", width=100, height=34, corner_radius=10,
            fg_color=COLORS["error"], hover_color=COLORS["error_dark"],
            font=ctk.CTkFont(size=12, weight="bold"),
            command=do_remove,
        ).pack(side="left", padx=4)

    # ══════════════════════════════════════════════════════════
    #  RUN MODEL PAGE
    # ══════════════════════════════════════════════════════════
    def _show_run_panel(self, model: dict):
        self._clear()
        self.title(f"{APP_NAME} — {model['name']}")

        cat = model.get("category", "other")
        cat_cfg = CATEGORY_CONFIG.get(cat, CATEGORY_CONFIG["other"])

        # Top bar with back button
        def left_bar(topbar):
            ctk.CTkButton(
                topbar, text="←  Back to Models", width=145, height=30, corner_radius=8,
                fg_color="transparent", hover_color=COLORS["bg_input"],
                border_width=1, border_color=COLORS["border"],
                text_color=COLORS["text_secondary"], font=ctk.CTkFont(size=12),
                command=self.show_dashboard,
            ).pack(side="left", padx=14)

        def right_bar(topbar):
            ctk.CTkLabel(
                topbar, text=f"{cat_cfg['icon']}  {model['name']}",
                font=ctk.CTkFont(size=14, weight="bold"), text_color=COLORS["text"]
            ).pack(side="right", padx=16)

        self._make_topbar(left_bar, right_bar)

        # Main content — two columns
        content = ctk.CTkFrame(self.container, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=28, pady=18)

        left_col = ctk.CTkFrame(content, fg_color="transparent")
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right_col = ctk.CTkFrame(content, fg_color="transparent")
        right_col.pack(side="right", fill="both", expand=True, padx=(8, 0))

        # ── INPUT CARD ──
        input_card = ctk.CTkFrame(left_col, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        input_card.pack(fill="both", expand=True)

        input_inner = ctk.CTkFrame(input_card, fg_color="transparent")
        input_inner.pack(fill="both", expand=True, padx=18, pady=16)

        ctk.CTkLabel(
            input_inner, text="Input",
            font=ctk.CTkFont(size=16, weight="bold"), text_color=COLORS["text"]
        ).pack(anchor="w")

        in_types = model.get("input_types", []) or ["text"]

        self.run_text_input = None
        self.run_file_path = None
        self.file_label = None

        if "text" in in_types:
            ctk.CTkLabel(
                input_inner, text="Enter your text:",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]
            ).pack(anchor="w", pady=(10, 4))
            self.run_text_input = ctk.CTkTextbox(
                input_inner, height=200, corner_radius=12,
                fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=1,
                text_color=COLORS["text"], font=ctk.CTkFont(size=13),
            )
            self.run_text_input.pack(fill="both", expand=True, pady=(0, 8))

        if any(t in in_types for t in ["image", "audio", "file"]):
            file_type = next((t for t in ["image", "audio", "file"] if t in in_types), "file")
            ctk.CTkLabel(
                input_inner, text=f"Select {file_type} file:",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_secondary"]
            ).pack(anchor="w", pady=(10, 4))

            file_row = ctk.CTkFrame(input_inner, fg_color=COLORS["bg_input"], corner_radius=10, border_width=1, border_color=COLORS["border"])
            file_row.pack(fill="x", pady=(0, 8))

            self.file_label = ctk.CTkLabel(
                file_row, text="  No file selected",
                font=ctk.CTkFont(size=12), text_color=COLORS["text_dim"]
            )
            self.file_label.pack(side="left", fill="x", expand=True, anchor="w", padx=10, pady=10)

            ftypes = [("All files", "*.*")]
            if "image" in in_types:
                ftypes = [("Images", "*.png *.jpg *.jpeg *.webp *.bmp"), ("All files", "*.*")]
            elif "audio" in in_types:
                ftypes = [("Audio", "*.wav *.mp3 *.flac *.ogg"), ("All files", "*.*")]

            def pick_file(ft=ftypes):
                path = filedialog.askopenfilename(filetypes=ft)
                if path:
                    self.run_file_path = path
                    self.file_label.configure(text=f"  📎 {os.path.basename(path)}", text_color=COLORS["text"])

            ctk.CTkButton(
                file_row, text="Browse", width=80, height=30, corner_radius=8,
                fg_color=COLORS["brand_dark"], hover_color=COLORS["brand"],
                font=ctk.CTkFont(size=12), command=pick_file,
            ).pack(side="right", padx=6, pady=6)

        # Run button
        self.run_btn = ctk.CTkButton(
            input_inner, text="▶  Run Model", height=46,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"],
            corner_radius=12,
            command=lambda: self._run_model(model),
        )
        self.run_btn.pack(fill="x", pady=(10, 0))

        # ── OUTPUT CARD ──
        output_card = ctk.CTkFrame(right_col, fg_color=COLORS["bg_card"], corner_radius=16, border_width=1, border_color=COLORS["border"])
        output_card.pack(fill="both", expand=True)

        output_inner = ctk.CTkFrame(output_card, fg_color="transparent")
        output_inner.pack(fill="both", expand=True, padx=18, pady=16)

        out_header = ctk.CTkFrame(output_inner, fg_color="transparent")
        out_header.pack(fill="x")
        ctk.CTkLabel(
            out_header, text="Output",
            font=ctk.CTkFont(size=16, weight="bold"), text_color=COLORS["text"]
        ).pack(side="left")

        self.run_status = ctk.CTkLabel(
            output_inner, text="Ready — click Run to start",
            font=ctk.CTkFont(size=12), text_color=COLORS["text_muted"]
        )
        self.run_status.pack(anchor="w", pady=(8, 6))

        self.run_output = ctk.CTkTextbox(
            output_inner, corner_radius=12,
            fg_color=COLORS["bg_input"], border_color=COLORS["border"], border_width=1,
            text_color=COLORS["success"], font=ctk.CTkFont(family="Consolas", size=13),
            state="disabled",
        )
        self.run_output.pack(fill="both", expand=True, pady=(0, 8))

        # Bottom actions
        actions = ctk.CTkFrame(output_inner, fg_color="transparent")
        actions.pack(fill="x")
        ctk.CTkButton(
            actions, text="📂  Open Output Folder", height=32,
            font=ctk.CTkFont(size=11),
            fg_color=COLORS["bg_input"], hover_color=COLORS["border"],
            border_width=1, border_color=COLORS["border"],
            text_color=COLORS["text_secondary"], corner_radius=8,
            command=lambda: os.startfile(self.output_dir) if os.name == "nt" else None,
        ).pack(side="left")

        slug = model.get("slug")
        if slug:
            ctk.CTkButton(
                actions, text="View on web ↗", height=32,
                font=ctk.CTkFont(size=11),
                fg_color="transparent", hover_color=COLORS["bg_input"],
                text_color=COLORS["brand_hover"], corner_radius=8,
                command=lambda: self._open_web(f"/marketplace/{slug}"),
            ).pack(side="right")

    def _run_model(self, model: dict):
        image_tag = model.get("docker_image_tag")
        if not image_tag:
            self.run_status.configure(text="⚠  No Docker image for this model", text_color=COLORS["error"])
            return

        # Check Docker is running
        if not is_docker_running():
            self.run_status.configure(
                text="⚠  Docker is not running. Please start Docker Desktop.",
                text_color=COLORS["error"]
            )
            return

        input_text = None
        if self.run_text_input:
            input_text = self.run_text_input.get("1.0", "end-1c").strip() or None

        input_file = self.run_file_path

        if not input_text and not input_file:
            self.run_status.configure(text="⚠  Please provide some input before running", text_color=COLORS["warning"])
            return

        self.run_btn.configure(state="disabled", text="⏳  Running...")
        self.run_status.configure(text="Running model... this may take a moment", text_color=COLORS["brand"])

        # Clear previous output
        self.run_output.configure(state="normal")
        self.run_output.delete("1.0", "end")
        self.run_output.configure(state="disabled")

        container_name = f"aimarket-{model['slug']}-run"
        model_output_dir = os.path.join(self.output_dir, model["slug"])

        def task():
            ok, output = run_model_container(
                image_tag=image_tag,
                container_name=container_name,
                input_text=input_text,
                input_file_path=input_file,
                output_dir=model_output_dir,
            )
            self.after(0, lambda: self._run_done(ok, output))

        threading.Thread(target=task, daemon=True).start()

    def _run_done(self, ok: bool, output: str):
        self.run_btn.configure(state="normal", text="▶  Run Model")
        self.run_output.configure(state="normal")
        self.run_output.delete("1.0", "end")

        if ok:
            self.run_status.configure(text="✓  Model completed successfully!", text_color=COLORS["success"])
            self.run_output.configure(text_color=COLORS["success"])
        else:
            self.run_status.configure(text="✗  Execution failed", text_color=COLORS["error"])
            self.run_output.configure(text_color=COLORS["error"])

        self.run_output.insert("1.0", output)
        self.run_output.configure(state="disabled")

    # ══════════════════════════════════════════════════════════
    #  AUTH ACTIONS
    # ══════════════════════════════════════════════════════════
    def _logout(self):
        self.api.logout()
        self.models = []
        self.show_login()
