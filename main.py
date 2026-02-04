"""
Password Manager - Main Entry Point
A secure desktop password manager application.
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from gui.login_dialog import LoginDialog
from gui.main_window import MainWindow
from gui.styles import MAIN_STYLE
from core.database import db


def main():
    """Main entry point."""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    app.setApplicationName("Password Manager")
    app.setStyle("Fusion")
    
    # Set global font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply global styles
    app.setStyleSheet(MAIN_STYLE)
    
    # Show login dialog
    login = LoginDialog()
    
    if login.exec():
        # Login successful, show main window
        window = MainWindow()
        window.show()
        
        exit_code = app.exec()
        
        # Cleanup
        db.close()
        
        sys.exit(exit_code)
    else:
        # Login cancelled
        db.close()
        sys.exit(0)


if __name__ == "__main__":
    main()
