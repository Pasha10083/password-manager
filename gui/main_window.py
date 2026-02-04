"""
Main application window with password list and sidebar.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QFrame, QSplitter, QMenu, QMessageBox, QFileDialog,
    QApplication
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QAction, QCursor

from core.database import db
from core.io_manager import io_manager
from .password_dialog import PasswordDialog
from .generator_dialog import GeneratorDialog
from .styles import COLORS

import pyperclip


class PasswordListItem(QWidget):
    """Custom widget for password list items."""
    
    def __init__(self, data: dict, parent=None):
        super().__init__(parent)
        self.data = data
        self._setup_ui()
    
    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        
        # Icon based on URL or category
        icon = "🔑"
        url = self.data.get("url", "").lower()
        if "google" in url:
            icon = "🔴"
        elif "facebook" in url or "fb.com" in url:
            icon = "🔵"
        elif "twitter" in url or "x.com" in url:
            icon = "🐦"
        elif "github" in url:
            icon = "🐙"
        elif "amazon" in url:
            icon = "📦"
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 16))
        layout.addWidget(icon_label)
        
        # Title and username
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        title_label = QLabel(self.data.get("title", "Без названия"))
        title_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {COLORS['text']};")
        info_layout.addWidget(title_label)
        
        username = self.data.get("username", "")
        if username:
            user_label = QLabel(username)
            user_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px;")
            info_layout.addWidget(user_label)
        
        layout.addLayout(info_layout, 1)
        
        # Favorite star
        if self.data.get("favorite"):
            star = QLabel("⭐")
            star.setFont(QFont("Segoe UI Emoji", 12))
            layout.addWidget(star)


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Password Manager")
        self.setMinimumSize(1000, 700)
        
        self._current_category = None
        self._favorites_only = False
        self._search_query = ""
        
        self._setup_ui()
        self._setup_menu()
        self._load_passwords()
    
    def _setup_ui(self):
        """Setup the main UI."""
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        content = self._create_content()
        main_layout.addWidget(content, 1)
    
    def _create_sidebar(self) -> QFrame:
        """Create the sidebar with categories."""
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setStyleSheet(f"background-color: {COLORS['surface']};")
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 20, 15, 20)
        layout.setSpacing(10)
        
        # Logo
        logo_layout = QHBoxLayout()
        logo = QLabel("🔐")
        logo.setFont(QFont("Segoe UI Emoji", 24))
        logo_layout.addWidget(logo)
        
        title = QLabel("Vault")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        logo_layout.addWidget(title)
        logo_layout.addStretch()
        
        layout.addLayout(logo_layout)
        layout.addSpacing(20)
        
        # Quick filters
        all_btn = QPushButton("📋  Все пароли")
        all_btn.setObjectName("sidebar-btn")
        all_btn.setStyleSheet(self._sidebar_btn_style(True))
        all_btn.clicked.connect(lambda: self._filter_by_category(None))
        all_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(all_btn)
        self._all_btn = all_btn
        
        fav_btn = QPushButton("⭐  Избранные")
        fav_btn.setObjectName("sidebar-btn")
        fav_btn.setStyleSheet(self._sidebar_btn_style(False))
        fav_btn.clicked.connect(self._filter_favorites)
        fav_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(fav_btn)
        self._fav_btn = fav_btn
        
        layout.addSpacing(20)
        
        # Categories section
        cat_header = QLabel("КАТЕГОРИИ")
        cat_header.setObjectName("section")
        layout.addWidget(cat_header)
        
        self.category_list = QListWidget()
        self.category_list.setStyleSheet(f"""
            QListWidget {{
                background-color: transparent;
                border: none;
            }}
            QListWidget::item {{
                padding: 10px;
                border-radius: 6px;
            }}
            QListWidget::item:selected {{
                background-color: {COLORS['primary']};
            }}
            QListWidget::item:hover:!selected {{
                background-color: {COLORS['surface_light']};
            }}
        """)
        self.category_list.itemClicked.connect(self._on_category_clicked)
        layout.addWidget(self.category_list, 1)
        
        # Add category button
        add_cat_btn = QPushButton("+ Новая категория")
        add_cat_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: {COLORS['text_secondary']};
                border: 2px dashed {COLORS['border']};
                padding: 10px;
                border-radius: 6px;
            }}
            QPushButton:hover {{
                border-color: {COLORS['primary']};
                color: {COLORS['primary']};
            }}
        """)
        add_cat_btn.clicked.connect(self._add_category)
        add_cat_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        layout.addWidget(add_cat_btn)
        
        self._load_categories()
        
        return sidebar
    
    def _sidebar_btn_style(self, active: bool) -> str:
        """Get sidebar button style."""
        bg = COLORS['primary'] if active else "transparent"
        return f"""
            QPushButton {{
                background-color: {bg};
                color: {COLORS['text']};
                border: none;
                padding: 12px 15px;
                border-radius: 6px;
                text-align: left;
                font-size: 13px;
            }}
            QPushButton:hover {{
                background-color: {COLORS['primary'] if active else COLORS['surface_light']};
            }}
        """
    
    def _create_content(self) -> QFrame:
        """Create the main content area."""
        content = QFrame()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)
        
        # Header with search and actions
        header = QHBoxLayout()
        
        # Search
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Поиск паролей...")
        self.search_input.setMaximumWidth(400)
        self.search_input.textChanged.connect(self._on_search)
        header.addWidget(self.search_input)
        
        header.addStretch()
        
        # Generator button
        gen_btn = QPushButton("🎲 Генератор")
        gen_btn.setObjectName("secondary")
        gen_btn.clicked.connect(self._open_generator)
        gen_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        header.addWidget(gen_btn)
        
        # Add button
        add_btn = QPushButton("+ Добавить")
        add_btn.clicked.connect(self._add_password)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        header.addWidget(add_btn)
        
        layout.addLayout(header)
        
        # Password list
        self.password_list = QListWidget()
        self.password_list.setStyleSheet(f"""
            QListWidget {{
                background-color: {COLORS['surface']};
                border: none;
                border-radius: 12px;
            }}
            QListWidget::item {{
                background-color: transparent;
                border: none;
                padding: 5px;
            }}
            QListWidget::item:selected {{
                background-color: {COLORS['surface_light']};
                border-radius: 8px;
            }}
            QListWidget::item:hover:!selected {{
                background-color: {COLORS['surface_light']};
                border-radius: 8px;
            }}
        """)
        self.password_list.setSpacing(2)
        self.password_list.itemDoubleClicked.connect(self._on_item_double_click)
        self.password_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.password_list.customContextMenuRequested.connect(self._show_context_menu)
        layout.addWidget(self.password_list)
        
        # Stats footer
        self.stats_label = QLabel()
        self.stats_label.setObjectName("subtitle")
        layout.addWidget(self.stats_label)
        
        return content
    
    def _setup_menu(self):
        """Setup the menu bar."""
        menubar = self.menuBar()
        menubar.setStyleSheet(f"""
            QMenuBar {{
                background-color: {COLORS['surface']};
                color: {COLORS['text']};
                padding: 5px;
            }}
            QMenuBar::item:selected {{
                background-color: {COLORS['surface_light']};
            }}
        """)
        
        # File menu
        file_menu = menubar.addMenu("Файл")
        
        export_json = QAction("Экспорт в JSON", self)
        export_json.triggered.connect(lambda: self._export("json"))
        file_menu.addAction(export_json)
        
        export_csv = QAction("Экспорт в CSV", self)
        export_csv.triggered.connect(lambda: self._export("csv"))
        file_menu.addAction(export_csv)
        
        file_menu.addSeparator()
        
        import_json = QAction("Импорт из JSON", self)
        import_json.triggered.connect(lambda: self._import("json"))
        file_menu.addAction(import_json)
        
        import_csv = QAction("Импорт из CSV", self)
        import_csv.triggered.connect(lambda: self._import("csv"))
        file_menu.addAction(import_csv)
        
        import_bw = QAction("Импорт из Bitwarden", self)
        import_bw.triggered.connect(lambda: self._import("bitwarden"))
        file_menu.addAction(import_bw)
        
        file_menu.addSeparator()
        
        exit_action = QAction("Выход", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def _load_categories(self):
        """Load categories into sidebar list."""
        self.category_list.clear()
        
        icons = {
            "users": "👥",
            "mail": "📧",
            "credit-card": "💳",
            "briefcase": "💼",
            "folder": "📁"
        }
        
        for cat in db.get_categories():
            icon = icons.get(cat.get("icon", "folder"), "📁")
            item = QListWidgetItem(f"{icon}  {cat['name']}")
            item.setData(Qt.ItemDataRole.UserRole, cat["id"])
            self.category_list.addItem(item)
    
    def _load_passwords(self):
        """Load passwords into the list."""
        self.password_list.clear()
        
        passwords = db.get_passwords(
            category_id=self._current_category,
            search_query=self._search_query,
            favorites_only=self._favorites_only
        )
        
        for pwd in passwords:
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, pwd["id"])
            item.setSizeHint(QSize(0, 60))
            
            widget = PasswordListItem(pwd)
            
            self.password_list.addItem(item)
            self.password_list.setItemWidget(item, widget)
        
        # Update stats
        stats = db.get_statistics()
        self.stats_label.setText(
            f"Всего паролей: {stats['total_passwords']} | "
            f"Избранных: {stats['favorites']} | "
            f"Категорий: {stats['categories']}"
        )
    
    def _filter_by_category(self, category_id: int):
        """Filter passwords by category."""
        self._current_category = category_id
        self._favorites_only = False
        
        # Update button styles
        self._all_btn.setStyleSheet(self._sidebar_btn_style(category_id is None))
        self._fav_btn.setStyleSheet(self._sidebar_btn_style(False))
        self.category_list.clearSelection()
        
        self._load_passwords()
    
    def _filter_favorites(self):
        """Show only favorite passwords."""
        self._current_category = None
        self._favorites_only = True
        
        self._all_btn.setStyleSheet(self._sidebar_btn_style(False))
        self._fav_btn.setStyleSheet(self._sidebar_btn_style(True))
        self.category_list.clearSelection()
        
        self._load_passwords()
    
    def _on_category_clicked(self, item: QListWidgetItem):
        """Handle category click."""
        category_id = item.data(Qt.ItemDataRole.UserRole)
        self._current_category = category_id
        self._favorites_only = False
        
        self._all_btn.setStyleSheet(self._sidebar_btn_style(False))
        self._fav_btn.setStyleSheet(self._sidebar_btn_style(False))
        
        self._load_passwords()
    
    def _on_search(self, text: str):
        """Handle search input change."""
        self._search_query = text
        self._load_passwords()
    
    def _add_password(self):
        """Open dialog to add new password."""
        dialog = PasswordDialog(self)
        dialog.password_saved.connect(self._load_passwords)
        dialog.exec()
    
    def _on_item_double_click(self, item: QListWidgetItem):
        """Handle double click on password item."""
        password_id = item.data(Qt.ItemDataRole.UserRole)
        dialog = PasswordDialog(self, password_id)
        dialog.password_saved.connect(self._load_passwords)
        dialog.exec()
    
    def _show_context_menu(self, pos):
        """Show context menu for password item."""
        item = self.password_list.itemAt(pos)
        if not item:
            return
        
        password_id = item.data(Qt.ItemDataRole.UserRole)
        password_data = db.get_password_by_id(password_id)
        
        menu = QMenu(self)
        
        copy_pass = QAction("📋 Копировать пароль", self)
        copy_pass.triggered.connect(lambda: self._copy_to_clipboard(password_data.get("password", "")))
        menu.addAction(copy_pass)
        
        copy_user = QAction("👤 Копировать логин", self)
        copy_user.triggered.connect(lambda: self._copy_to_clipboard(password_data.get("username", "")))
        menu.addAction(copy_user)
        
        menu.addSeparator()
        
        edit = QAction("✏️ Редактировать", self)
        edit.triggered.connect(lambda: self._edit_password(password_id))
        menu.addAction(edit)
        
        toggle_fav = QAction("⭐ Избранное", self)
        toggle_fav.triggered.connect(lambda: self._toggle_favorite(password_id))
        menu.addAction(toggle_fav)
        
        menu.addSeparator()
        
        delete = QAction("🗑️ Удалить", self)
        delete.triggered.connect(lambda: self._delete_password(password_id))
        menu.addAction(delete)
        
        menu.exec(QCursor.pos())
    
    def _copy_to_clipboard(self, text: str):
        """Copy text to clipboard."""
        if text:
            pyperclip.copy(text)
    
    def _edit_password(self, password_id: int):
        """Open edit dialog for password."""
        dialog = PasswordDialog(self, password_id)
        dialog.password_saved.connect(self._load_passwords)
        dialog.exec()
    
    def _toggle_favorite(self, password_id: int):
        """Toggle favorite status."""
        db.toggle_favorite(password_id)
        self._load_passwords()
    
    def _delete_password(self, password_id: int):
        """Delete a password entry."""
        reply = QMessageBox.question(
            self, "Удаление",
            "Вы уверены, что хотите удалить эту запись?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            db.delete_password(password_id)
            self._load_passwords()
    
    def _open_generator(self):
        """Open password generator dialog."""
        dialog = GeneratorDialog(self)
        dialog.exec()
    
    def _add_category(self):
        """Add new category."""
        from PyQt6.QtWidgets import QInputDialog
        
        name, ok = QInputDialog.getText(self, "Новая категория", "Название:")
        if ok and name:
            db.add_category(name)
            self._load_categories()
    
    def _export(self, format_type: str):
        """Export passwords."""
        if format_type == "json":
            filepath, _ = QFileDialog.getSaveFileName(
                self, "Экспорт в JSON", "", "JSON Files (*.json)"
            )
            if filepath:
                count = io_manager.export_to_json(filepath)
                QMessageBox.information(self, "Экспорт", f"Экспортировано записей: {count}")
        else:
            filepath, _ = QFileDialog.getSaveFileName(
                self, "Экспорт в CSV", "", "CSV Files (*.csv)"
            )
            if filepath:
                count = io_manager.export_to_csv(filepath)
                QMessageBox.information(self, "Экспорт", f"Экспортировано записей: {count}")
    
    def _import(self, format_type: str):
        """Import passwords."""
        if format_type == "json":
            filepath, _ = QFileDialog.getOpenFileName(
                self, "Импорт из JSON", "", "JSON Files (*.json)"
            )
            if filepath:
                count = io_manager.import_from_json(filepath)
                QMessageBox.information(self, "Импорт", f"Импортировано записей: {count}")
                self._load_passwords()
                self._load_categories()
        elif format_type == "csv":
            filepath, _ = QFileDialog.getOpenFileName(
                self, "Импорт из CSV", "", "CSV Files (*.csv)"
            )
            if filepath:
                count = io_manager.import_from_csv(filepath)
                QMessageBox.information(self, "Импорт", f"Импортировано записей: {count}")
                self._load_passwords()
                self._load_categories()
        else:  # bitwarden
            filepath, _ = QFileDialog.getOpenFileName(
                self, "Импорт из Bitwarden", "", "JSON Files (*.json)"
            )
            if filepath:
                count = io_manager.import_from_bitwarden(filepath)
                QMessageBox.information(self, "Импорт", f"Импортировано записей: {count}")
                self._load_passwords()
                self._load_categories()
