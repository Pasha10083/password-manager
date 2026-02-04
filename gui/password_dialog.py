"""
Password add/edit dialog.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTextEdit, QComboBox,
    QFrame, QCheckBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.database import db
from core.generator import password_generator
from .generator_dialog import GeneratorDialog
from .styles import COLORS

import pyperclip


class PasswordDialog(QDialog):
    """Dialog for adding or editing password entries."""
    
    password_saved = pyqtSignal()
    
    def __init__(self, parent=None, password_id: int = None):
        super().__init__(parent)
        self.password_id = password_id
        self.is_edit = password_id is not None
        
        title = "Редактировать запись" if self.is_edit else "Новая запись"
        self.setWindowTitle(title)
        self.setFixedSize(520, 700)
        self.setModal(True)
        
        self._setup_ui()
        
        if self.is_edit:
            self._load_password()
    
    def _setup_ui(self):
        """Setup the UI components."""
        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(30, 25, 30, 25)
        
        # Title
        title_text = "✏️ Редактировать" if self.is_edit else "➕ Новая запись"
        title = QLabel(title_text)
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Name field
        layout.addWidget(self._create_label("Название"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Например: Google Account")
        self.title_input.setMinimumHeight(42)
        layout.addWidget(self.title_input)
        
        # URL field
        layout.addWidget(self._create_label("URL"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://example.com")
        self.url_input.setMinimumHeight(42)
        layout.addWidget(self.url_input)
        
        # Username field
        layout.addWidget(self._create_label("Логин / Email"))
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("user@example.com")
        self.username_input.setMinimumHeight(42)
        layout.addWidget(self.username_input)
        
        # Password field
        layout.addWidget(self._create_label("Пароль"))
        password_layout = QHBoxLayout()
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("••••••••")
        self.password_input.setMinimumHeight(42)
        password_layout.addWidget(self.password_input)
        
        # Toggle visibility
        self.show_btn = QPushButton("👁")
        self.show_btn.setObjectName("icon-btn")
        self.show_btn.setFixedSize(40, 40)
        self.show_btn.setCheckable(True)
        self.show_btn.clicked.connect(self._toggle_password_visibility)
        self.show_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        password_layout.addWidget(self.show_btn)
        
        # Generate button
        generate_btn = QPushButton("🎲")
        generate_btn.setObjectName("icon-btn")
        generate_btn.setFixedSize(40, 40)
        generate_btn.setToolTip("Сгенерировать пароль")
        generate_btn.clicked.connect(self._open_generator)
        generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        password_layout.addWidget(generate_btn)
        
        layout.addLayout(password_layout)
        
        # Category field
        layout.addWidget(self._create_label("Категория"))
        self.category_combo = QComboBox()
        self.category_combo.addItem("Без категории", 0)
        for cat in db.get_categories():
            self.category_combo.addItem(cat["name"], cat["id"])
        layout.addWidget(self.category_combo)
        
        # Notes field
        layout.addWidget(self._create_label("Заметки"))
        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Дополнительная информация...")
        self.notes_input.setMaximumHeight(80)
        layout.addWidget(self.notes_input)
        
        # Favorite checkbox
        self.favorite_cb = QCheckBox("Добавить в избранное")
        layout.addWidget(self.favorite_cb)
        
        layout.addStretch()
        
        # Action buttons
        buttons_layout = QHBoxLayout()
        
        cancel_btn = QPushButton("Отмена")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        buttons_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self._save)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        buttons_layout.addWidget(save_btn)
        
        layout.addLayout(buttons_layout)
    
    def _create_label(self, text: str) -> QLabel:
        """Create a section label."""
        label = QLabel(text.upper())
        label.setObjectName("section")
        return label
    
    def _load_password(self):
        """Load password data for editing."""
        data = db.get_password_by_id(self.password_id)
        if data:
            self.title_input.setText(data.get("title", ""))
            self.url_input.setText(data.get("url", ""))
            self.username_input.setText(data.get("username", ""))
            self.password_input.setText(data.get("password", ""))
            self.notes_input.setPlainText(data.get("notes", ""))
            self.favorite_cb.setChecked(bool(data.get("favorite")))
            
            # Set category
            category_id = data.get("category_id", 0)
            index = self.category_combo.findData(category_id)
            if index >= 0:
                self.category_combo.setCurrentIndex(index)
    
    def _toggle_password_visibility(self):
        """Toggle password visibility."""
        if self.show_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.show_btn.setText("🙈")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.show_btn.setText("👁")
    
    def _open_generator(self):
        """Open password generator dialog."""
        dialog = GeneratorDialog(self)
        dialog.password_selected.connect(self.password_input.setText)
        dialog.exec()
    
    def _save(self):
        """Save the password entry."""
        title = self.title_input.text().strip()
        if not title:
            self.title_input.setFocus()
            return
        
        password = self.password_input.text()
        if not password:
            self.password_input.setFocus()
            return
        
        category_id = self.category_combo.currentData()
        
        if self.is_edit:
            db.update_password(
                password_id=self.password_id,
                title=title,
                password=password,
                username=self.username_input.text(),
                url=self.url_input.text(),
                notes=self.notes_input.toPlainText(),
                category_id=category_id,
                favorite=self.favorite_cb.isChecked()
            )
        else:
            db.add_password(
                title=title,
                password=password,
                username=self.username_input.text(),
                url=self.url_input.text(),
                notes=self.notes_input.toPlainText(),
                category_id=category_id,
                favorite=self.favorite_cb.isChecked()
            )
        
        self.password_saved.emit()
        self.accept()
