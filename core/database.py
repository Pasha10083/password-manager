"""
Database module for storing passwords and settings.
Uses SQLite with encrypted data storage.
"""

import sqlite3
import os
from pathlib import Path
from datetime import datetime
from typing import List, Optional, Dict, Any

from .crypto import crypto_manager


class Database:
    """SQLite database manager for password storage."""
    
    def __init__(self, db_path: str = None):
        if db_path is None:
            # Default to data folder in app directory
            app_dir = Path(__file__).parent.parent
            data_dir = app_dir / "data"
            data_dir.mkdir(exist_ok=True)
            db_path = str(data_dir / "vault.db")
        
        self.db_path = db_path
        self._conn = None
    
    def connect(self):
        """Establish database connection."""
        self._conn = sqlite3.connect(self.db_path)
        self._conn.row_factory = sqlite3.Row
        self._create_tables()
    
    def close(self):
        """Close database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
    
    def _create_tables(self):
        """Create database tables if they don't exist."""
        cursor = self._conn.cursor()
        
        # Settings table (stores master password hash and salt)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        
        # Categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                icon TEXT DEFAULT 'folder',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Passwords table (encrypted data)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS passwords (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                username TEXT,
                password TEXT NOT NULL,
                url TEXT,
                notes TEXT,
                category_id INTEGER,
                favorite INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)
        
        self._conn.commit()
    
    # Settings methods
    def get_setting(self, key: str) -> Optional[str]:
        """Get a setting value."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT value FROM settings WHERE key = ?", (key,))
        row = cursor.fetchone()
        return row["value"] if row else None
    
    def set_setting(self, key: str, value: str):
        """Set a setting value."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, value)
        )
        self._conn.commit()
    
    def is_vault_initialized(self) -> bool:
        """Check if vault has been initialized with a master password."""
        return self.get_setting("master_hash") is not None
    
    # Category methods
    def add_category(self, name: str, icon: str = "folder") -> int:
        """Add a new category."""
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO categories (name, icon) VALUES (?, ?)",
            (name, icon)
        )
        self._conn.commit()
        return cursor.lastrowid
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """Get all categories."""
        cursor = self._conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]
    
    def update_category(self, category_id: int, name: str, icon: str = None):
        """Update a category."""
        cursor = self._conn.cursor()
        if icon:
            cursor.execute(
                "UPDATE categories SET name = ?, icon = ? WHERE id = ?",
                (name, icon, category_id)
            )
        else:
            cursor.execute(
                "UPDATE categories SET name = ? WHERE id = ?",
                (name, category_id)
            )
        self._conn.commit()
    
    def delete_category(self, category_id: int):
        """Delete a category (passwords will have NULL category)."""
        cursor = self._conn.cursor()
        cursor.execute(
            "UPDATE passwords SET category_id = NULL WHERE category_id = ?",
            (category_id,)
        )
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        self._conn.commit()
    
    # Password methods
    def add_password(
        self,
        title: str,
        password: str,
        username: str = "",
        url: str = "",
        notes: str = "",
        category_id: int = None,
        favorite: bool = False
    ) -> int:
        """Add a new password entry (encrypts sensitive data)."""
        # Encrypt sensitive fields
        encrypted_password = crypto_manager.encrypt(password)
        encrypted_username = crypto_manager.encrypt(username) if username else ""
        encrypted_notes = crypto_manager.encrypt(notes) if notes else ""
        
        cursor = self._conn.cursor()
        cursor.execute("""
            INSERT INTO passwords 
            (title, username, password, url, notes, category_id, favorite)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            title,
            encrypted_username,
            encrypted_password,
            url,
            encrypted_notes,
            category_id,
            1 if favorite else 0
        ))
        self._conn.commit()
        return cursor.lastrowid
    
    def get_passwords(
        self,
        category_id: int = None,
        search_query: str = None,
        favorites_only: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Get password entries with optional filtering.
        Returns decrypted data.
        """
        cursor = self._conn.cursor()
        
        query = """
            SELECT p.*, c.name as category_name 
            FROM passwords p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE 1=1
        """
        params = []
        
        if category_id is not None:
            query += " AND p.category_id = ?"
            params.append(category_id)
        
        if favorites_only:
            query += " AND p.favorite = 1"
        
        if search_query:
            query += " AND (p.title LIKE ? OR p.url LIKE ?)"
            search_pattern = f"%{search_query}%"
            params.extend([search_pattern, search_pattern])
        
        query += " ORDER BY p.title"
        
        cursor.execute(query, params)
        results = []
        
        for row in cursor.fetchall():
            entry = dict(row)
            # Decrypt sensitive fields
            try:
                entry["password"] = crypto_manager.decrypt(entry["password"])
                if entry["username"]:
                    entry["username"] = crypto_manager.decrypt(entry["username"])
                if entry["notes"]:
                    entry["notes"] = crypto_manager.decrypt(entry["notes"])
            except Exception:
                # Skip entries that can't be decrypted
                continue
            results.append(entry)
        
        return results
    
    def get_password_by_id(self, password_id: int) -> Optional[Dict[str, Any]]:
        """Get a single password entry by ID."""
        cursor = self._conn.cursor()
        cursor.execute("""
            SELECT p.*, c.name as category_name 
            FROM passwords p
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.id = ?
        """, (password_id,))
        
        row = cursor.fetchone()
        if not row:
            return None
        
        entry = dict(row)
        # Decrypt sensitive fields
        entry["password"] = crypto_manager.decrypt(entry["password"])
        if entry["username"]:
            entry["username"] = crypto_manager.decrypt(entry["username"])
        if entry["notes"]:
            entry["notes"] = crypto_manager.decrypt(entry["notes"])
        
        return entry
    
    def update_password(
        self,
        password_id: int,
        title: str = None,
        password: str = None,
        username: str = None,
        url: str = None,
        notes: str = None,
        category_id: int = None,
        favorite: bool = None
    ):
        """Update a password entry."""
        updates = []
        params = []
        
        if title is not None:
            updates.append("title = ?")
            params.append(title)
        
        if password is not None:
            updates.append("password = ?")
            params.append(crypto_manager.encrypt(password))
        
        if username is not None:
            updates.append("username = ?")
            params.append(crypto_manager.encrypt(username) if username else "")
        
        if url is not None:
            updates.append("url = ?")
            params.append(url)
        
        if notes is not None:
            updates.append("notes = ?")
            params.append(crypto_manager.encrypt(notes) if notes else "")
        
        if category_id is not None:
            updates.append("category_id = ?")
            params.append(category_id if category_id > 0 else None)
        
        if favorite is not None:
            updates.append("favorite = ?")
            params.append(1 if favorite else 0)
        
        if updates:
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(password_id)
            
            cursor = self._conn.cursor()
            cursor.execute(
                f"UPDATE passwords SET {', '.join(updates)} WHERE id = ?",
                params
            )
            self._conn.commit()
    
    def delete_password(self, password_id: int):
        """Delete a password entry."""
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM passwords WHERE id = ?", (password_id,))
        self._conn.commit()
    
    def toggle_favorite(self, password_id: int) -> bool:
        """Toggle favorite status and return new status."""
        cursor = self._conn.cursor()
        cursor.execute(
            "UPDATE passwords SET favorite = NOT favorite WHERE id = ?",
            (password_id,)
        )
        self._conn.commit()
        
        cursor.execute("SELECT favorite FROM passwords WHERE id = ?", (password_id,))
        row = cursor.fetchone()
        return bool(row["favorite"]) if row else False
    
    def get_statistics(self) -> Dict[str, int]:
        """Get vault statistics."""
        cursor = self._conn.cursor()
        
        cursor.execute("SELECT COUNT(*) as count FROM passwords")
        total = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM passwords WHERE favorite = 1")
        favorites = cursor.fetchone()["count"]
        
        cursor.execute("SELECT COUNT(*) as count FROM categories")
        categories = cursor.fetchone()["count"]
        
        return {
            "total_passwords": total,
            "favorites": favorites,
            "categories": categories
        }


# Singleton instance
db = Database()
