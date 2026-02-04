"""
Import/Export module for password data.
Supports CSV and JSON formats with encryption options.
"""

import json
import csv
import io
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional

from .crypto import crypto_manager
from .database import db


class IOManager:
    """Handles import and export of password data."""
    
    def export_to_json(
        self,
        filepath: str,
        encrypted: bool = False,
        master_password: str = None
    ) -> int:
        """
        Export all passwords to JSON file.
        
        Args:
            filepath: Path to save the JSON file
            encrypted: If True, encrypt the entire file
            master_password: Required if encrypted=True
            
        Returns:
            Number of exported entries
        """
        passwords = db.get_passwords()
        categories = db.get_categories()
        
        export_data = {
            "version": "1.0",
            "exported_at": datetime.now().isoformat(),
            "categories": categories,
            "passwords": passwords
        }
        
        json_str = json.dumps(export_data, indent=2, ensure_ascii=False)
        
        if encrypted:
            if not master_password:
                raise ValueError("Master password required for encrypted export")
            # Use the current crypto manager to encrypt
            json_str = crypto_manager.encrypt(json_str)
        
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json_str)
        
        return len(passwords)
    
    def import_from_json(
        self,
        filepath: str,
        encrypted: bool = False,
        master_password: str = None
    ) -> int:
        """
        Import passwords from JSON file.
        
        Args:
            filepath: Path to the JSON file
            encrypted: If True, decrypt the file first
            master_password: Required if encrypted=True
            
        Returns:
            Number of imported entries
        """
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        
        if encrypted:
            if not master_password:
                raise ValueError("Master password required for encrypted import")
            content = crypto_manager.decrypt(content)
        
        data = json.loads(content)
        
        # Import categories first
        category_mapping = {}  # old_id -> new_id
        for cat in data.get("categories", []):
            try:
                new_id = db.add_category(cat["name"], cat.get("icon", "folder"))
                category_mapping[cat["id"]] = new_id
            except Exception:
                # Category might already exist
                existing = [c for c in db.get_categories() if c["name"] == cat["name"]]
                if existing:
                    category_mapping[cat["id"]] = existing[0]["id"]
        
        # Import passwords
        imported = 0
        for pwd in data.get("passwords", []):
            try:
                category_id = None
                if pwd.get("category_id"):
                    category_id = category_mapping.get(pwd["category_id"])
                
                db.add_password(
                    title=pwd["title"],
                    password=pwd["password"],
                    username=pwd.get("username", ""),
                    url=pwd.get("url", ""),
                    notes=pwd.get("notes", ""),
                    category_id=category_id,
                    favorite=pwd.get("favorite", False)
                )
                imported += 1
            except Exception as e:
                print(f"Failed to import entry: {e}")
        
        return imported
    
    def export_to_csv(self, filepath: str) -> int:
        """
        Export passwords to CSV file (unencrypted).
        
        Args:
            filepath: Path to save the CSV file
            
        Returns:
            Number of exported entries
        """
        passwords = db.get_passwords()
        
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "title", "username", "password", "url", "notes", 
                "category", "favorite"
            ])
            
            for pwd in passwords:
                writer.writerow([
                    pwd["title"],
                    pwd.get("username", ""),
                    pwd["password"],
                    pwd.get("url", ""),
                    pwd.get("notes", ""),
                    pwd.get("category_name", ""),
                    "Yes" if pwd.get("favorite") else "No"
                ])
        
        return len(passwords)
    
    def import_from_csv(self, filepath: str) -> int:
        """
        Import passwords from CSV file.
        
        Expected columns: title, username, password, url, notes, category, favorite
        
        Args:
            filepath: Path to the CSV file
            
        Returns:
            Number of imported entries
        """
        imported = 0
        categories_cache = {c["name"]: c["id"] for c in db.get_categories()}
        
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            
            for row in reader:
                try:
                    # Handle category
                    category_id = None
                    category_name = row.get("category", "").strip()
                    if category_name:
                        if category_name not in categories_cache:
                            new_id = db.add_category(category_name)
                            categories_cache[category_name] = new_id
                        category_id = categories_cache[category_name]
                    
                    # Parse favorite
                    favorite = row.get("favorite", "").lower() in ("yes", "true", "1")
                    
                    db.add_password(
                        title=row.get("title", row.get("name", "Untitled")),
                        password=row.get("password", ""),
                        username=row.get("username", row.get("login", "")),
                        url=row.get("url", row.get("website", "")),
                        notes=row.get("notes", ""),
                        category_id=category_id,
                        favorite=favorite
                    )
                    imported += 1
                except Exception as e:
                    print(f"Failed to import row: {e}")
        
        return imported
    
    def import_from_bitwarden(self, filepath: str) -> int:
        """
        Import from Bitwarden JSON export.
        
        Args:
            filepath: Path to Bitwarden export file
            
        Returns:
            Number of imported entries
        """
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        imported = 0
        categories_cache = {c["name"]: c["id"] for c in db.get_categories()}
        
        # Process folders as categories
        folders = {f["id"]: f["name"] for f in data.get("folders", [])}
        
        for item in data.get("items", []):
            if item.get("type") != 1:  # Only login items
                continue
            
            try:
                login = item.get("login", {})
                
                # Handle folder/category
                category_id = None
                folder_id = item.get("folderId")
                if folder_id and folder_id in folders:
                    folder_name = folders[folder_id]
                    if folder_name not in categories_cache:
                        new_id = db.add_category(folder_name)
                        categories_cache[folder_name] = new_id
                    category_id = categories_cache[folder_name]
                
                db.add_password(
                    title=item.get("name", "Untitled"),
                    password=login.get("password", ""),
                    username=login.get("username", ""),
                    url=login.get("uris", [{}])[0].get("uri", "") if login.get("uris") else "",
                    notes=item.get("notes", ""),
                    category_id=category_id,
                    favorite=item.get("favorite", False)
                )
                imported += 1
            except Exception as e:
                print(f"Failed to import Bitwarden entry: {e}")
        
        return imported


# Singleton instance
io_manager = IOManager()
