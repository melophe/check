"""
Clipboard module
Copy text to system clipboard.
"""
import pyperclip


def copy_to_clipboard(text: str) -> None:
    """Copy text to clipboard.

    Args:
        text: Text to copy.
    """
    pyperclip.copy(text)
