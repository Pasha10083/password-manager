"""
Styles and themes for the password manager GUI.
Modern dark theme with accent colors.
"""

# Color palette
COLORS = {
    "background": "#1a1a2e",
    "surface": "#16213e",
    "surface_light": "#1f3460",
    "primary": "#e94560",
    "primary_dark": "#c73e54",
    "secondary": "#0f3460",
    "accent": "#00d9ff",
    "text": "#ffffff",
    "text_secondary": "#a0a0a0",
    "success": "#00C851",
    "warning": "#ffbb33",
    "error": "#ff4444",
    "border": "#2a2a4a",
}

# Main stylesheet
MAIN_STYLE = f"""
QMainWindow, QDialog {{
    background-color: {COLORS['background']};
    color: {COLORS['text']};
}}

QWidget {{
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}}

/* Buttons */
QPushButton {{
    background-color: {COLORS['primary']};
    color: {COLORS['text']};
    border: none;
    padding: 10px 20px;
    border-radius: 6px;
    font-weight: bold;
    min-height: 20px;
}}

QPushButton:hover {{
    background-color: {COLORS['primary_dark']};
}}

QPushButton:pressed {{
    background-color: #a33548;
}}

QPushButton:disabled {{
    background-color: {COLORS['surface_light']};
    color: {COLORS['text_secondary']};
}}

QPushButton#secondary {{
    background-color: {COLORS['surface_light']};
}}

QPushButton#secondary:hover {{
    background-color: {COLORS['secondary']};
}}

QPushButton#icon-btn {{
    background-color: transparent;
    padding: 8px;
    border-radius: 4px;
}}

QPushButton#icon-btn:hover {{
    background-color: {COLORS['surface_light']};
}}

/* Input fields */
QLineEdit, QTextEdit {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: 2px solid {COLORS['border']};
    border-radius: 6px;
    padding: 10px;
    selection-background-color: {COLORS['primary']};
}}

QLineEdit::placeholder {{
    color: {COLORS['text_secondary']};
}}

QLineEdit:focus, QTextEdit:focus {{
    border-color: {COLORS['primary']};
}}

QLineEdit:disabled {{
    background-color: {COLORS['surface_light']};
    color: {COLORS['text_secondary']};
}}

/* Labels */
QLabel {{
    color: {COLORS['text']};
}}

QLabel#title {{
    font-size: 24px;
    font-weight: bold;
    color: {COLORS['text']};
}}

QLabel#subtitle {{
    font-size: 14px;
    color: {COLORS['text_secondary']};
}}

QLabel#section {{
    font-size: 12px;
    font-weight: bold;
    color: {COLORS['text_secondary']};
    text-transform: uppercase;
    letter-spacing: 1px;
}}

/* List widgets */
QListWidget {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: none;
    border-radius: 8px;
    padding: 5px;
    outline: none;
}}

QListWidget::item {{
    background-color: transparent;
    padding: 12px;
    border-radius: 6px;
    margin: 2px 0;
}}

QListWidget::item:selected {{
    background-color: {COLORS['primary']};
}}

QListWidget::item:hover:!selected {{
    background-color: {COLORS['surface_light']};
}}

/* Combo boxes */
QComboBox {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: 2px solid {COLORS['border']};
    border-radius: 6px;
    padding: 10px;
    min-width: 150px;
}}

QComboBox:hover {{
    border-color: {COLORS['surface_light']};
}}

QComboBox::drop-down {{
    border: none;
    width: 30px;
}}

QComboBox::down-arrow {{
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid {COLORS['text']};
    margin-right: 10px;
}}

QComboBox QAbstractItemView {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: 2px solid {COLORS['border']};
    border-radius: 6px;
    selection-background-color: {COLORS['primary']};
}}

/* Checkboxes */
QCheckBox {{
    color: {COLORS['text']};
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 20px;
    height: 20px;
    border: 2px solid {COLORS['border']};
    border-radius: 4px;
    background-color: {COLORS['surface']};
}}

QCheckBox::indicator:checked {{
    background-color: {COLORS['primary']};
    border-color: {COLORS['primary']};
}}

QCheckBox::indicator:hover {{
    border-color: {COLORS['primary']};
}}

/* Sliders */
QSlider::groove:horizontal {{
    background-color: {COLORS['surface_light']};
    height: 8px;
    border-radius: 4px;
}}

QSlider::handle:horizontal {{
    background-color: {COLORS['primary']};
    width: 20px;
    height: 20px;
    margin: -6px 0;
    border-radius: 10px;
}}

QSlider::handle:horizontal:hover {{
    background-color: {COLORS['primary_dark']};
}}

QSlider::sub-page:horizontal {{
    background-color: {COLORS['primary']};
    border-radius: 4px;
}}

/* Progress bars */
QProgressBar {{
    background-color: {COLORS['surface_light']};
    border: none;
    border-radius: 4px;
    height: 8px;
    text-align: center;
}}

QProgressBar::chunk {{
    background-color: {COLORS['primary']};
    border-radius: 4px;
}}

/* Scroll bars */
QScrollBar:vertical {{
    background-color: {COLORS['surface']};
    width: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:vertical {{
    background-color: {COLORS['surface_light']};
    border-radius: 6px;
    min-height: 30px;
}}

QScrollBar::handle:vertical:hover {{
    background-color: {COLORS['border']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background-color: {COLORS['surface']};
    height: 12px;
    border-radius: 6px;
}}

QScrollBar::handle:horizontal {{
    background-color: {COLORS['surface_light']};
    border-radius: 6px;
    min-width: 30px;
}}

/* Tab widget */
QTabWidget::pane {{
    background-color: {COLORS['surface']};
    border: none;
    border-radius: 8px;
}}

QTabBar::tab {{
    background-color: {COLORS['surface_light']};
    color: {COLORS['text_secondary']};
    padding: 10px 20px;
    margin-right: 2px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
}}

QTabBar::tab:selected {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
}}

QTabBar::tab:hover:!selected {{
    background-color: {COLORS['secondary']};
}}

/* Tooltips */
QToolTip {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 4px;
    padding: 5px;
}}

/* Frames */
QFrame#card {{
    background-color: {COLORS['surface']};
    border-radius: 12px;
    padding: 20px;
}}

/* Splitter */
QSplitter::handle {{
    background-color: {COLORS['border']};
}}

QSplitter::handle:horizontal {{
    width: 2px;
}}

/* Menu */
QMenu {{
    background-color: {COLORS['surface']};
    color: {COLORS['text']};
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    padding: 5px;
}}

QMenu::item {{
    padding: 8px 30px;
    border-radius: 4px;
}}

QMenu::item:selected {{
    background-color: {COLORS['primary']};
}}

QMenu::separator {{
    height: 1px;
    background-color: {COLORS['border']};
    margin: 5px 10px;
}}

/* Message boxes */
QMessageBox {{
    background-color: {COLORS['background']};
}}

QMessageBox QLabel {{
    color: {COLORS['text']};
}}
"""

# Login screen specific styles
LOGIN_STYLE = f"""
QWidget#login-container {{
    background-color: {COLORS['surface']};
    border-radius: 16px;
}}

QLabel#logo {{
    font-size: 48px;
}}

QLabel#app-name {{
    font-size: 28px;
    font-weight: bold;
    color: {COLORS['text']};
}}
"""
