"""
Password generator dialog.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QSlider, QCheckBox,
    QFrame, QProgressBar
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.generator import password_generator
from .styles import COLORS

import pyperclip


class GeneratorDialog(QDialog):
    """Dialog for generating secure passwords."""
    
    password_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Генератор паролей")
        self.setFixedSize(450, 450)
        self.setModal(True)
        
        self._setup_ui()
        self._generate_password()
    
    def _setup_ui(self):
        """Setup the UI components."""
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("🎲 Генератор паролей")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Password display
        password_frame = QFrame()
        password_frame.setObjectName("card")
        password_layout = QHBoxLayout(password_frame)
        
        self.password_display = QLineEdit()
        self.password_display.setReadOnly(True)
        self.password_display.setFont(QFont("Consolas", 14))
        self.password_display.setStyleSheet(f"""
            QLineEdit {{
                background-color: {COLORS['background']};
                border: none;
                padding: 15px;
                font-family: Consolas, monospace;
            }}
        """)
        password_layout.addWidget(self.password_display)
        
        # Copy button
        copy_btn = QPushButton("📋")
        copy_btn.setObjectName("icon-btn")
        copy_btn.setFixedSize(40, 40)
        copy_btn.setToolTip("Копировать")
        copy_btn.clicked.connect(self._copy_password)
        copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        password_layout.addWidget(copy_btn)
        
        # Regenerate button
        regen_btn = QPushButton("🔄")
        regen_btn.setObjectName("icon-btn")
        regen_btn.setFixedSize(40, 40)
        regen_btn.setToolTip("Сгенерировать новый")
        regen_btn.clicked.connect(self._generate_password)
        regen_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        password_layout.addWidget(regen_btn)
        
        layout.addWidget(password_frame)
        
        # Strength indicator
        strength_layout = QHBoxLayout()
        strength_layout.addWidget(QLabel("Надёжность:"))
        self.strength_label = QLabel()
        self.strength_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        strength_layout.addWidget(self.strength_label)
        strength_layout.addStretch()
        layout.addLayout(strength_layout)
        
        self.strength_bar = QProgressBar()
        self.strength_bar.setTextVisible(False)
        self.strength_bar.setFixedHeight(8)
        layout.addWidget(self.strength_bar)
        
        # Length slider
        length_layout = QHBoxLayout()
        length_layout.addWidget(QLabel("Длина:"))
        self.length_label = QLabel("16")
        self.length_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        length_layout.addStretch()
        length_layout.addWidget(self.length_label)
        layout.addLayout(length_layout)
        
        self.length_slider = QSlider(Qt.Orientation.Horizontal)
        self.length_slider.setMinimum(8)
        self.length_slider.setMaximum(64)
        self.length_slider.setValue(16)
        self.length_slider.valueChanged.connect(self._on_length_changed)
        layout.addWidget(self.length_slider)
        
        # Options
        options_label = QLabel("СИМВОЛЫ")
        options_label.setObjectName("section")
        layout.addWidget(options_label)
        
        options_layout = QHBoxLayout()
        
        self.lowercase_cb = QCheckBox("a-z")
        self.lowercase_cb.setChecked(True)
        self.lowercase_cb.stateChanged.connect(self._on_option_changed)
        options_layout.addWidget(self.lowercase_cb)
        
        self.uppercase_cb = QCheckBox("A-Z")
        self.uppercase_cb.setChecked(True)
        self.uppercase_cb.stateChanged.connect(self._on_option_changed)
        options_layout.addWidget(self.uppercase_cb)
        
        self.digits_cb = QCheckBox("0-9")
        self.digits_cb.setChecked(True)
        self.digits_cb.stateChanged.connect(self._on_option_changed)
        options_layout.addWidget(self.digits_cb)
        
        self.special_cb = QCheckBox("!@#$")
        self.special_cb.setChecked(True)
        self.special_cb.stateChanged.connect(self._on_option_changed)
        options_layout.addWidget(self.special_cb)
        
        layout.addLayout(options_layout)
        
        layout.addStretch()
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        buttons_layout.addWidget(cancel_btn)
        
        use_btn = QPushButton("Использовать")
        use_btn.clicked.connect(self._use_password)
        use_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        buttons_layout.addWidget(use_btn)
        
        layout.addLayout(buttons_layout)
    
    def _generate_password(self):
        """Generate a new password with current settings."""
        password_generator.length = self.length_slider.value()
        password_generator.use_lowercase = self.lowercase_cb.isChecked()
        password_generator.use_uppercase = self.uppercase_cb.isChecked()
        password_generator.use_digits = self.digits_cb.isChecked()
        password_generator.use_special = self.special_cb.isChecked()
        
        try:
            password = password_generator.generate()
            self.password_display.setText(password)
            self._update_strength(password)
        except ValueError as e:
            self.password_display.setText("Выберите хотя бы один тип символов")
    
    def _update_strength(self, password: str):
        """Update strength indicator."""
        strength = password_generator.calculate_strength(password)
        
        self.strength_label.setText(strength["level"])
        self.strength_label.setStyleSheet(f"color: {strength['color']};")
        
        # Map entropy to progress (0-100)
        progress = min(100, int(strength["entropy"] * 100 / 128))
        self.strength_bar.setValue(progress)
        self.strength_bar.setStyleSheet(f"""
            QProgressBar::chunk {{
                background-color: {strength['color']};
                border-radius: 4px;
            }}
        """)
    
    def _on_length_changed(self, value: int):
        """Handle length slider change."""
        self.length_label.setText(str(value))
        self._generate_password()
    
    def _on_option_changed(self):
        """Handle option checkbox change."""
        self._generate_password()
    
    def _copy_password(self):
        """Copy password to clipboard."""
        password = self.password_display.text()
        if password and password != "Выберите хотя бы один тип символов":
            pyperclip.copy(password)
    
    def _use_password(self):
        """Use the generated password."""
        password = self.password_display.text()
        if password and password != "Выберите хотя бы один тип символов":
            self.password_selected.emit(password)
            self.accept()
