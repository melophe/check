"""
Screenshot module
Capture screen region.
"""
import mss
from PIL import Image


def capture_region(x: int, y: int, width: int, height: int) -> Image.Image:
    """Capture screenshot of specified region.

    Args:
        x: Top-left X coordinate.
        y: Top-left Y coordinate.
        width: Width.
        height: Height.

    Returns:
        PIL Image object.
    """
    with mss.mss() as sct:
        region = {
            "left": x,
            "top": y,
            "width": width,
            "height": height
        }
        screenshot = sct.grab(region)
        # Convert mss screenshot to PIL Image
        img = Image.frombytes("RGB", screenshot.size, screenshot.bgra, "raw", "BGRX")
        return img
