"""
Screen OCR App - Main Application
Capture a specified screen region, perform OCR, and copy the text to clipboard.
Uses pynput + GlobalHotKeys for hotkey handling.
"""
import tkinter as tk
from tkinter import messagebox
import threading
from typing import Optional, Tuple
from pynput import keyboard

from region_selector import select_region
from screenshot import capture_region
from ocr_engine import extract_text
from clipboard import copy_to_clipboard
from notifier import notify_completion
from config import save_region, load_region


class ScreenOCRApp:
    """Screenshot OCR Application"""
    
    HOTKEY = 'Ctrl+Shift+F'
    
    def __init__(self):
        self.region: Optional[Tuple[int, int, int, int]] = None
        self.running = True
        self.hotkey_listener = None
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Screen OCR Tool")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        self._setup_ui()
        
        # Load saved settings
        self._load_saved_region()
        
        # Window close event
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        
    def _setup_ui(self):
        """Build UI components"""
        # Title
        title_label = tk.Label(
            self.root,
            text="Screen OCR Tool",
            font=("Meiryo UI", 16, "bold")
        )
        title_label.pack(pady=20)
        
        # Description
        desc_label = tk.Label(
            self.root,
            text="画面の指定範囲をOCRしてクリップボードにコピー",
            font=("Meiryo UI", 10)
        )
        desc_label.pack()
        
        # Region setting button
        self.set_region_btn = tk.Button(
            self.root,
            text="範囲を設定",
            font=("Meiryo UI", 12),
            width=20,
            height=2,
            command=self._set_region
        )
        self.set_region_btn.pack(pady=20)
        
        # Status display
        self.status_frame = tk.Frame(self.root)
        self.status_frame.pack(pady=10, fill=tk.X, padx=20)
        
        self.region_label = tk.Label(
            self.status_frame,
            text="範囲: 未設定",
            font=("Meiryo UI", 10),
            fg="gray"
        )
        self.region_label.pack()
        
        self.hotkey_label = tk.Label(
            self.status_frame,
            text=f"ホットキー: {self.HOTKEY}",
            font=("Meiryo UI", 10)
        )
        self.hotkey_label.pack()
        
        # Status bar
        self.statusbar = tk.Label(
            self.root,
            text="範囲を設定してください",
            bd=1,
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=("Meiryo UI", 9)
        )
        self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
        
    def _set_region(self):
        """Start region selection mode"""
        # Temporarily hide the window
        self.root.withdraw()
        self.root.update()
        
        # Wait briefly before starting region selection
        import time
        time.sleep(0.3)
        
        try:
            region = select_region()
        except Exception as e:
            print(f"Error during region selection: {e}")
            region = None
        
        # Show the window again
        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        
        if region:
            self.region = region
            x, y, w, h = region
            self.region_label.config(
                text=f"範囲: ({x}, {y}) - {w}x{h}",
                fg="green"
            )
            self.statusbar.config(text=f"準備完了 - {self.HOTKEY} でOCR実行")
            
            # Save settings
            save_region(region)
            
            # Register hotkey
            self._start_hotkey_listener()
        else:
            self.statusbar.config(text="範囲設定がキャンセルされました")
    
    def _load_saved_region(self):
        """Load saved region settings"""
        region = load_region()
        if region:
            self.region = region
            x, y, w, h = region
            self.region_label.config(
                text=f"範囲: ({x}, {y}) - {w}x{h}",
                fg="green"
            )
            self.statusbar.config(text=f"設定を復元しました - {self.HOTKEY} でOCR実行")
            self._start_hotkey_listener()
    
    def _start_hotkey_listener(self):
        """Start GlobalHotKeys listener"""
        # Stop existing listener
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        
        # Use GlobalHotKeys
        self.hotkey_listener = keyboard.GlobalHotKeys({
            '<ctrl>+<shift>+f': self._on_hotkey_pressed
        })
        self.hotkey_listener.start()
        print("GlobalHotKeys listener started for <ctrl>+<shift>+f")
    
    def _on_hotkey_pressed(self):
        """Callback when hotkey is pressed"""
        print("Hotkey pressed! Ctrl+Shift+F detected")
        # Execute in tkinter thread
        self.root.after(0, self._execute_ocr)
        
    def _execute_ocr(self):
        """Execute OCR processing (in separate thread)"""
        if not self.region:
            return
            
        thread = threading.Thread(target=self._do_ocr, daemon=True)
        thread.start()
        
    def _do_ocr(self):
        """OCR processing core logic"""
        try:
            x, y, w, h = self.region
            
            # Capture screenshot
            image = capture_region(x, y, w, h)
            
            # Run OCR
            text = extract_text(image)
            
            if text:
                # Copy to clipboard
                copy_to_clipboard(text)
                notify_completion(success=True)
                
                # Update status (in GUI thread)
                self.root.after(0, lambda: self.statusbar.config(
                    text=f"コピー完了: {len(text)}文字"
                ))
            else:
                notify_completion(success=False)
                self.root.after(0, lambda: self.statusbar.config(
                    text="テキストが検出されませんでした"
                ))
                
        except Exception as e:
            notify_completion(success=False)
            self.root.after(0, lambda: self.statusbar.config(
                text=f"エラー: {str(e)}"
            ))
            
    def _on_close(self):
        """Application shutdown handler"""
        self.running = False
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        self.root.destroy()
        
    def run(self):
        """Run the application"""
        self.root.mainloop()


def main():
    app = ScreenOCRApp()
    app.run()


if __name__ == '__main__':
    main()
