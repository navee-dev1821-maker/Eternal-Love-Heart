"""Main desktop application entry point for Eternal Animated Love Heart."""

import ctypes
import sys
import tkinter as tk
from tkinter import colorchooser, messagebox
from typing import Callable, Optional

from config import AppConfig
from heart_animation import HeartAnimationEngine


def apply_windows_dark_titlebar(window: tk.Tk | tk.Toplevel) -> None:
    """Enable Windows 11 dark title bar if supported; silently ignore otherwise."""
    if sys.platform != "win32":
        return
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        dwmwa_use_immersive_dark_mode = 20
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, dwmwa_use_immersive_dark_mode, ctypes.byref(value), ctypes.sizeof(value)
        )
    except Exception:
        pass


class CustomizationDialog(tk.Toplevel):
    """Dark Romantic Luxury dialog for customizing names, messages, and colors."""

    def __init__(
        self,
        parent: tk.Tk,
        config: AppConfig,
        on_apply: Callable[[AppConfig], None],
    ) -> None:
        super().__init__(parent)
        self.title("Customize Eternal Love Heart")
        self.configure(bg="#0D0214")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        apply_windows_dark_titlebar(self)

        self._config = config
        self._on_apply = on_apply

        self._sender_var = tk.StringVar(value=config.sender_name)
        self._receiver_var = tk.StringVar(value=config.receiver_name)
        self._center_var = tk.StringVar(value=config.center_message)
        self._footer_var = tk.StringVar(value=config.footer_message)

        self._bg_color = config.background_color
        self._heart_color = config.heart_primary_color
        self._primary_color = config.primary_text_color
        self._secondary_color = config.secondary_text_color

        self._build_ui()
        self._center_over_parent(parent)

    def _center_over_parent(self, parent: tk.Tk) -> None:
        self.update_idletasks()
        pw, ph = parent.winfo_width(), parent.winfo_height()
        px, py = parent.winfo_rootx(), parent.winfo_rooty()
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        x = px + max(0, (pw - w) // 2)
        y = py + max(0, (ph - h) // 2)
        self.geometry(f"+{x}+{y}")

    def _build_ui(self) -> None:
        pad_x = 20
        container = tk.Frame(self, bg="#0D0214", padx=pad_x, pady=18)
        container.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            container,
            text="Customize Your Heart",
            bg="#0D0214",
            fg="#FFD700",
            font=("Georgia", 15, "bold"),
        ).grid(row=0, column=0, columnspan=2, pady=(0, 14), sticky="w")

        fields = [
            ("Sender Name:", self._sender_var),
            ("Receiver Name:", self._receiver_var),
            ("Center Message:", self._center_var),
            ("Footer Message:", self._footer_var),
        ]

        row = 1
        for label_text, var in fields:
            tk.Label(
                container,
                text=label_text,
                bg="#0D0214",
                fg="#FFF4D2",
                font=("Georgia", 10),
            ).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 12))

            entry = tk.Entry(
                container,
                textvariable=var,
                width=28,
                bg="#1A0626",
                fg="#FFF4D2",
                insertbackground="#FFD700",
                relief=tk.FLAT,
                highlightthickness=1,
                highlightbackground="#5C3D12",
                highlightcolor="#FFD700",
                font=("Segoe UI", 10),
            )
            entry.grid(row=row, column=1, sticky="ew", pady=5)
            row += 1

        if self._config.allow_custom_messages:
            tk.Label(
                container,
                text="Extra Messages\n(one per line):",
                bg="#0D0214",
                fg="#FFF4D2",
                font=("Georgia", 10),
                justify=tk.LEFT,
            ).grid(row=row, column=0, sticky="nw", pady=6, padx=(0, 12))

            self._custom_text = tk.Text(
                container,
                width=28,
                height=3,
                bg="#1A0626",
                fg="#FFF4D2",
                insertbackground="#FFD700",
                relief=tk.FLAT,
                highlightthickness=1,
                highlightbackground="#5C3D12",
                highlightcolor="#FFD700",
                font=("Segoe UI", 9),
            )
            self._custom_text.insert("1.0", "\n".join(self._config.custom_messages))
            self._custom_text.grid(row=row, column=1, sticky="ew", pady=6)
            row += 1
        else:
            self._custom_text = None

        if self._config.allow_custom_colors:
            color_frame = tk.Frame(container, bg="#0D0214")
            color_frame.grid(row=row, column=0, columnspan=2, pady=(10, 6), sticky="ew")

            tk.Label(
                color_frame,
                text="Theme Colors:",
                bg="#0D0214",
                fg="#FFD700",
                font=("Georgia", 10, "bold"),
            ).pack(anchor="w", pady=(0, 6))

            btn_grid = tk.Frame(color_frame, bg="#0D0214")
            btn_grid.pack(fill=tk.X)

            self._make_color_button(btn_grid, "Background", lambda: self._bg_color, self._set_bg).grid(
                row=0, column=0, padx=4, pady=3, sticky="ew"
            )
            self._make_color_button(btn_grid, "Heart Gold", lambda: self._heart_color, self._set_heart).grid(
                row=0, column=1, padx=4, pady=3, sticky="ew"
            )
            self._make_color_button(btn_grid, "Neon Text", lambda: self._primary_color, self._set_primary).grid(
                row=1, column=0, padx=4, pady=3, sticky="ew"
            )
            self._make_color_button(btn_grid, "Golden White", lambda: self._secondary_color, self._set_secondary).grid(
                row=1, column=1, padx=4, pady=3, sticky="ew"
            )
            btn_grid.columnconfigure(0, weight=1)
            btn_grid.columnconfigure(1, weight=1)
            row += 1

        actions = tk.Frame(container, bg="#0D0214")
        actions.grid(row=row, column=0, columnspan=2, pady=(14, 0), sticky="e")

        tk.Button(
            actions,
            text="Cancel",
            command=self.destroy,
            bg="#1A0626",
            fg="#FFF4D2",
            activebackground="#2E0B42",
            activeforeground="#FFD700",
            relief=tk.FLAT,
            padx=14,
            pady=6,
            font=("Georgia", 9),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 8))

        tk.Button(
            actions,
            text="Apply & Restart",
            command=self._apply,
            bg="#5C3D12",
            fg="#FFF4D2",
            activebackground="#8A5C1B",
            activeforeground="#FFFFFF",
            relief=tk.FLAT,
            padx=16,
            pady=6,
            font=("Georgia", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

    def _make_color_button(
        self,
        parent: tk.Frame,
        label: str,
        getter: Callable[[], str],
        setter: Callable[[str], None],
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=f"{label} ({getter()})",
            bg="#1A0626",
            fg="#FFF4D2",
            activebackground="#2E0B42",
            activeforeground="#FFD700",
            relief=tk.FLAT,
            highlightthickness=1,
            highlightbackground="#5C3D12",
            padx=8,
            pady=4,
            font=("Segoe UI", 8),
            cursor="hand2",
        )

        def pick() -> None:
            chosen = colorchooser.askcolor(color=getter(), title=f"Choose {label}", parent=self)
            if chosen and chosen[1]:
                setter(chosen[1])
                btn.configure(text=f"{label} ({chosen[1]})")

        btn.configure(command=pick)
        return btn

    def _set_bg(self, c: str) -> None:
        self._bg_color = c

    def _set_heart(self, c: str) -> None:
        self._heart_color = c

    def _set_primary(self, c: str) -> None:
        self._primary_color = c

    def _set_secondary(self, c: str) -> None:
        self._secondary_color = c

    def _apply(self) -> None:
        self._config.sender_name = self._sender_var.get().strip()
        self._config.receiver_name = self._receiver_var.get().strip()
        self._config.center_message = self._center_var.get().strip() or "I LOVE YOU"
        self._config.footer_message = self._footer_var.get().strip() or "Forever Yours"
        self._config.background_color = self._bg_color
        self._config.heart_primary_color = self._heart_color
        self._config.primary_text_color = self._primary_color
        self._config.secondary_text_color = self._secondary_color

        if self._custom_text is not None:
            raw = self._custom_text.get("1.0", tk.END).splitlines()
            self._config.custom_messages = [line.strip() for line in raw if line.strip()]

        self._on_apply(self._config)
        self.destroy()


class EternalLoveApp:
    """Main desktop application window managing the canvas, controls, and lifecycle."""

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or AppConfig()
        self.root = tk.Tk()
        self.root.title(self.config.app_title)
        self.root.configure(bg=self.config.background_color)
        self.root.minsize(self.config.min_width, self.config.min_height)

        self._is_fullscreen = False
        self._configure_window_geometry()
        apply_windows_dark_titlebar(self.root)

        self.canvas = tk.Canvas(
            self.root,
            bg=self.config.background_color,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.engine = HeartAnimationEngine(self.canvas, self.config)
        self._build_controls()
        self._bind_events()

    def _configure_window_geometry(self) -> None:
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        width = min(self.config.default_width, int(screen_w * 0.9))
        height = min(self.config.default_height, int(screen_h * 0.88))
        x = max(0, (screen_w - width) // 2)
        y = max(0, (screen_h - height) // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _build_controls(self) -> None:
        """Create subtle luxury control buttons anchored in the bottom-right."""
        self.controls = tk.Frame(self.root, bg=self.config.background_color)
        self.controls.place(relx=0.98, rely=0.97, anchor="se")

        btn_style = {
            "bg": "#14051F",
            "fg": "#FFF4D2",
            "activebackground": "#2E0D42",
            "activeforeground": "#FFD700",
            "relief": tk.FLAT,
            "highlightthickness": 1,
            "highlightbackground": "#6E4F15",
            "padx": 12,
            "pady": 5,
            "font": ("Georgia", 9),
            "cursor": "hand2",
        }

        tk.Button(self.controls, text="↻ Restart", command=self.restart_animation, **btn_style).pack(
            side=tk.LEFT, padx=4
        )
        tk.Button(self.controls, text="✦ Customize", command=self.open_customize, **btn_style).pack(
            side=tk.LEFT, padx=4
        )
        tk.Button(self.controls, text="⛶ Fullscreen", command=self.toggle_fullscreen, **btn_style).pack(
            side=tk.LEFT, padx=4
        )
        tk.Button(self.controls, text="✕ Exit", command=self.exit_app, **btn_style).pack(
            side=tk.LEFT, padx=(4, 0)
        )

    def _bind_events(self) -> None:
        self.canvas.bind("<Configure>", self._on_resize)
        self.root.bind("<F11>", lambda _e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda _e: self.exit_fullscreen())
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

    def _on_resize(self, event: tk.Event) -> None:
        self.engine.resize(event.width, event.height)

    def restart_animation(self) -> None:
        self.engine.restart()

    def open_customize(self) -> None:
        CustomizationDialog(self.root, self.config, self._on_config_updated)

    def _on_config_updated(self, updated: AppConfig) -> None:
        self.root.configure(bg=updated.background_color)
        self.controls.configure(bg=updated.background_color)
        self.engine.apply_config(updated, restart=True)

    def toggle_fullscreen(self) -> None:
        self._is_fullscreen = not self._is_fullscreen
        self.root.attributes("-fullscreen", self._is_fullscreen)

    def exit_fullscreen(self) -> None:
        if self._is_fullscreen:
            self._is_fullscreen = False
            self.root.attributes("-fullscreen", False)

    def exit_app(self) -> None:
        self.engine.stop()
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def run(self) -> None:
        self.engine.start()
        self.root.mainloop()


def main() -> int:
    """Application entry point with top-level error handling."""
    try:
        app = EternalLoveApp()
        app.run()
        return 0
    except Exception as exc:
        try:
            messagebox.showerror("Application Error", f"An unexpected error occurred:\n{exc}")
        except Exception:
            print(f"Fatal error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
