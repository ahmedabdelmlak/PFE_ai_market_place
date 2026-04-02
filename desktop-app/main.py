"""
AI Market Desktop App — Main Entry Point
Checks Docker installation, then launches the app.
"""

import sys
import webbrowser
import customtkinter as ctk

from config import COLORS, APP_NAME, APP_VERSION, DOCKER_DOWNLOAD_URL, WINDOW_WIDTH, WINDOW_HEIGHT
from docker_manager import is_docker_installed, is_docker_running, get_docker_version


def _center_window(win, w, h):
    """Center a window on screen."""
    win.update_idletasks()
    x = (win.winfo_screenwidth() - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


def show_docker_required():
    """Show a polished dialog telling the user Docker is required."""
    root = ctk.CTk()
    root.title(f"{APP_NAME}")
    root.geometry("520x380")
    root.resizable(False, False)
    root.configure(fg_color=COLORS["bg_dark"])
    _center_window(root, 520, 380)

    frame = ctk.CTkFrame(
        root, fg_color=COLORS["bg_card"], corner_radius=20,
        border_width=1, border_color=COLORS["border"]
    )
    frame.pack(fill="both", expand=True, padx=24, pady=24)

    installed = is_docker_installed()

    # Icon
    icon_text = "🐳" if installed else "⚙️"
    ctk.CTkLabel(frame, text=icon_text, font=ctk.CTkFont(size=52)).pack(pady=(30, 8))

    # Title
    title = "Docker Is Not Running" if installed else "Docker Required"
    ctk.CTkLabel(
        frame, text=title,
        font=ctk.CTkFont(size=22, weight="bold"), text_color=COLORS["text"]
    ).pack(pady=(0, 6))

    # Description
    if installed:
        version = get_docker_version() or "Docker Desktop"
        msg = (f"{version} is installed but the engine is not running.\n\n"
               "Please start Docker Desktop from your system tray\n"
               "and click 'Retry' once it's ready.")
    else:
        msg = ("AI Market needs Docker Desktop to download and run\n"
               "AI models on your machine.\n\n"
               "Install Docker Desktop (free), then restart this app.")

    ctk.CTkLabel(
        frame, text=msg, font=ctk.CTkFont(size=13),
        text_color=COLORS["text_secondary"], wraplength=420, justify="center"
    ).pack(pady=(0, 24))

    btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
    btn_frame.pack(pady=(0, 20))

    if installed:
        # Retry button
        def retry():
            if is_docker_running():
                root.destroy()
                _launch_app()
            else:
                retry_btn.configure(text="Still not running...", text_color=COLORS["warning"])
                root.after(1500, lambda: retry_btn.configure(text="Retry", text_color=COLORS["text"]))

        retry_btn = ctk.CTkButton(
            btn_frame, text="Retry", font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"], corner_radius=12,
            height=42, width=140, command=retry,
        )
        retry_btn.pack(side="left", padx=6)
    else:
        ctk.CTkButton(
            btn_frame, text="Download Docker", font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["brand"], hover_color=COLORS["brand_hover"], corner_radius=12,
            height=42, width=180,
            command=lambda: webbrowser.open(DOCKER_DOWNLOAD_URL),
        ).pack(side="left", padx=6)

    ctk.CTkButton(
        btn_frame, text="Exit", font=ctk.CTkFont(size=14),
        fg_color=COLORS["bg_input"], hover_color=COLORS["border"],
        text_color=COLORS["text_secondary"], corner_radius=12,
        height=42, width=100,
        command=lambda: sys.exit(0),
    ).pack(side="left", padx=6)

    root.mainloop()


def _launch_app():
    """Import and run the main application."""
    from app import AIMarketApp
    app = AIMarketApp()
    app.mainloop()


def main():
    """Entry point: check Docker, then launch app."""
    if not is_docker_installed() or not is_docker_running():
        show_docker_required()
        return
    _launch_app()


if __name__ == "__main__":
    main()
