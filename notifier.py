"""
Notification module
Notify user of completion using Windows system sounds.
"""
import winsound


def notify_completion(success: bool = True) -> None:
    """Notify completion status.

    Args:
        success: True for success, False for failure.
    """
    if success:
        # Windows standard notification sound
        winsound.MessageBeep(winsound.MB_OK)
    else:
        # Windows standard error sound
        winsound.MessageBeep(winsound.MB_ICONHAND)
