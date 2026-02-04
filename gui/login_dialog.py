"""
Login dialog for master password entry and vault creation.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QWidget, QMessageBox,
    QFrame, QSpacerItem, QSizePolicy
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

from core.crypto import crypto_manager
from core.database import db
from .styles import COLORS


class LoginDialog(QDialog):
    """Dialog for unlocking the vault or creating a new one."""
    
    login_successful = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Password Manager")
        self.setFixedSize(450, 500)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self._setup_ui()
        self._check_vault_status()
    
    def _setup_ui(self):
        """Setup the UI components."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Main container
        container = QFrame()
        container.setObjectName("card")
        container.setStyleSheet(f"""
            QFrame#card {{
                background-color: {COLORS['surface']};
                border-radius: 16px;
            }}
        """)
        
        container_layout = QVBoxLayout(container)
        container_layout.setSpacing(20)
        container_layout.setContentsMargins(40, 40, 40, 40)
        
        # Logo
        logo_label = QLabel("🔐")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setFont(QFont("Segoe UI Emoji", 48))
        container_layout.addWidget(logo_label)
        
        # Title
        title_label = QLabel("Password Manager")
        title_label.setObjectName("title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(title_label)
        
        # Subtitle (changes based on vault status)
        self.subtitle_label = QLabel("Введите мастер-пароль")
        self.subtitle_label.setObjectName("subtitle")
        self.subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(self.subtitle_label)
        
        container_layout.addSpacing(20)
        
        # Password input
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Мастер-пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.returnPressed.connect(self._on_submit)
        container_layout.addWidget(self.password_input)
        
        # Confirm password (for new vault)
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Подтвердите пароль")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.returnPressed.connect(self._on_submit)
        self.confirm_input.hide()
        container_layout.addWidget(self.confirm_input)
        
        # Error label
        self.error_label = QLabel()
        self.error_label.setStyleSheet(f"color: {COLORS['error']};")
        self.error_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.error_label.hide()
        container_layout.addWidget(self.error_label)
        
        container_layout.addSpacing(10)
        
        # Submit button
        self.submit_btn = QPushButton("Разблокировать")
        self.submit_btn.clicked.connect(self._on_submit)
        self.submit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        container_layout.addWidget(self.submit_btn)
        
        # Spacer
        container_layout.addStretch()
        
        # Version info
        version_label = QLabel("v1.0.0")
        version_label.setObjectName("subtitle")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        container_layout.addWidget(version_label)
        
        layout.addWidget(container)
    
    def _check_vault_status(self):
        """Check if vault exists and update UI accordingly."""
        db.connect()
        
        if db.is_vault_initialized():
            self.subtitle_label.setText("Введите мастер-пароль для разблокировки")
            self.submit_btn.setText("Разблокировать")
            self.confirm_input.hide()
            self._is_new_vault = False
        else:
            self.subtitle_label.setText("Создайте мастер-пароль для нового хранилища")
            self.submit_btn.setText("Создать хранилище")
            self.confirm_input.show()
            self._is_new_vault = True
    
    def _on_submit(self):
        """Handle submit button click."""
        password = self.password_input.text()
        
        if not password:
            self._show_error("Введите пароль")
            return
        
        if self._is_new_vault:
            self._create_vault(password)
        else:
            self._unlock_vault(password)
    
    def _create_vault(self, password: str):
        """Create a new vault with the given master password."""
        confirm = self.confirm_input.text()
        
        if password != confirm:
            self._show_error("Пароли не совпадают")
            return
        
        if len(password) < 8:
            self._show_error("Пароль должен быть не менее 8 символов")
            return
        
        # Generate salt and hash password
        salt = crypto_manager.generate_salt()
        password_hash = crypto_manager.hash_master_password(password)
        
        # Store in database
        db.set_setting("master_hash", password_hash)
        db.set_setting("salt", salt.hex())
        
        # Initialize crypto manager
        crypto_manager.initialize(password, salt)
        
        # Create default categories
        db.add_category("Социальные сети", "users")
        db.add_category("Почта", "mail")
        db.add_category("Банки", "credit-card")
        db.add_category("Работа", "briefcase")
        
        self.login_successful.emit()
        self.accept()
    
    def _unlock_vault(self, password: str):
        """Unlock existing vault with master password."""
        stored_hash = db.get_setting("master_hash")
        stored_salt = bytes.fromhex(db.get_setting("salt"))
        
        if not crypto_manager.verify_master_password(password, stored_hash):
            self._show_error("Неверный пароль")
            return
        
        # Initialize crypto manager
        crypto_manager.initialize(password, stored_salt)
        
        self.login_successful.emit()
        self.accept()
    
    def _show_error(self, message: str):
        """Show error message."""
        self.error_label.setText(message)
        self.error_label.show()
    
    def mousePressEvent(self, event):
        """Handle mouse press for window dragging."""
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
    
    def mouseMoveEvent(self, event):
        """Handle mouse move for window dragging."""
        if event.buttons() == Qt.MouseButton.LeftButton and hasattr(self, '_drag_pos'):
            self.move(event.globalPosition().toPoint() - self._drag_pos)
