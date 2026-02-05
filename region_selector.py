"""
Region selector module
GUI for selecting rectangular region on screen via mouse drag.
"""
import tkinter as tk
from typing import Optional, Tuple
import ctypes


# DPI scaling support (Windows)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except:
    pass


class RegionSelector:
    """Overlay window for selecting screen region."""

    def __init__(self):
        self.start_x: int = 0
        self.start_y: int = 0
        self.current_x: int = 0
        self.current_y: int = 0
        self.region: Optional[Tuple[int, int, int, int]] = None
        self.selecting = False

    def select_region(self) -> Optional[Tuple[int, int, int, int]]:
        """Show region selection GUI and return selected region."""
        self.root = tk.Tk()
        self.root.withdraw()  # Hide main window

        # Get screen size
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()

        # Overlay window
        self.overlay = tk.Toplevel(self.root)
        self.overlay.attributes('-fullscreen', True)
        self.overlay.attributes('-topmost', True)
        self.overlay.attributes('-alpha', 0.3)
        self.overlay.configure(bg='black')
        self.overlay.overrideredirect(True)

        # Selection rectangle window (for border display)
        self.rect_window = None

        # Instruction label
        self.label = tk.Label(
            self.overlay,
            text="Drag to select region | Esc to cancel",
            font=("Meiryo UI", 16, "bold"),
            bg='yellow',
            fg='black',
            padx=20,
            pady=10
        )
        self.label.place(relx=0.5, y=50, anchor='n')

        # Event bindings
        self.overlay.bind('<ButtonPress-1>', self._on_press)
        self.overlay.bind('<B1-Motion>', self._on_drag)
        self.overlay.bind('<ButtonRelease-1>', self._on_release)
        self.overlay.bind('<Escape>', self._on_cancel)
        self.overlay.focus_force()

        self.root.mainloop()
        return self.region

    def _create_rect_window(self):
        """Create window showing selection rectangle."""
        if self.rect_window:
            self.rect_window.destroy()

        x1 = min(self.start_x, self.current_x)
        y1 = min(self.start_y, self.current_y)
        x2 = max(self.start_x, self.current_x)
        y2 = max(self.start_y, self.current_y)

        width = x2 - x1
        height = y2 - y1

        if width < 5 or height < 5:
            return

        self.rect_window = tk.Toplevel(self.root)
        self.rect_window.overrideredirect(True)
        self.rect_window.attributes('-topmost', True)
        self.rect_window.geometry(f"{width}x{height}+{x1}+{y1}")

        # Show border only
        self.rect_window.configure(bg='red')

        # Create inner frame to show only border
        border = 3
        inner = tk.Frame(self.rect_window, bg='white')
        inner.place(x=border, y=border,
                   width=max(1, width - border*2),
                   height=max(1, height - border*2))

        # Set transparency
        self.rect_window.attributes('-alpha', 0.7)

    def _on_press(self, event):
        """Mouse button pressed."""
        self.selecting = True
        self.start_x = event.x_root
        self.start_y = event.y_root
        self.current_x = event.x_root
        self.current_y = event.y_root

    def _on_drag(self, event):
        """Mouse dragging."""
        if not self.selecting:
            return
        self.current_x = event.x_root
        self.current_y = event.y_root
        self._create_rect_window()

    def _on_release(self, event):
        """Mouse button released."""
        if not self.selecting:
            return

        self.current_x = event.x_root
        self.current_y = event.y_root

        x1 = min(self.start_x, self.current_x)
        y1 = min(self.start_y, self.current_y)
        x2 = max(self.start_x, self.current_x)
        y2 = max(self.start_y, self.current_y)

        width = x2 - x1
        height = y2 - y1

        if width > 10 and height > 10:
            self.region = (x1, y1, width, height)

        self._cleanup()

    def _on_cancel(self, event):
        """Cancel selection."""
        self.region = None
        self._cleanup()

    def _cleanup(self):
        """Close windows."""
        if self.rect_window:
            self.rect_window.destroy()
        self.overlay.destroy()
        self.root.quit()
        self.root.destroy()


def select_region(parent=None) -> Optional[Tuple[int, int, int, int]]:
    """Execute region selection.

    Returns:
        (x, y, width, height) tuple, or None if cancelled.
    """
    selector = RegionSelector()
    return selector.select_region()
