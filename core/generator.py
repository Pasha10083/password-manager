"""
Password generator module.
Generates secure random passwords with customizable options.
"""

import secrets
import string
import math


class PasswordGenerator:
    """Generates secure random passwords."""
    
    # Character sets
    LOWERCASE = string.ascii_lowercase
    UPPERCASE = string.ascii_uppercase
    DIGITS = string.digits
    SPECIAL = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    def __init__(self):
        self.length = 16
        self.use_lowercase = True
        self.use_uppercase = True
        self.use_digits = True
        self.use_special = True
        self.exclude_ambiguous = True  # Exclude 0, O, l, 1, I
    
    def _get_charset(self) -> str:
        """Build character set based on current settings."""
        charset = ""
        
        if self.use_lowercase:
            charset += self.LOWERCASE
        if self.use_uppercase:
            charset += self.UPPERCASE
        if self.use_digits:
            charset += self.DIGITS
        if self.use_special:
            charset += self.SPECIAL
            
        if self.exclude_ambiguous:
            ambiguous = "0O1lI"
            charset = "".join(c for c in charset if c not in ambiguous)
        
        return charset
    
    def generate(self, length: int = None) -> str:
        """
        Generate a random password.
        
        Args:
            length: Password length (uses self.length if not specified)
            
        Returns:
            Generated password string
        """
        if length is None:
            length = self.length
            
        charset = self._get_charset()
        if not charset:
            raise ValueError("At least one character type must be enabled")
        
        # Generate password ensuring at least one character from each enabled set
        password = []
        required_chars = []
        
        if self.use_lowercase:
            chars = self.LOWERCASE
            if self.exclude_ambiguous:
                chars = "".join(c for c in chars if c not in "lI")
            required_chars.append(secrets.choice(chars))
            
        if self.use_uppercase:
            chars = self.UPPERCASE
            if self.exclude_ambiguous:
                chars = "".join(c for c in chars if c not in "OI")
            required_chars.append(secrets.choice(chars))
            
        if self.use_digits:
            chars = self.DIGITS
            if self.exclude_ambiguous:
                chars = "".join(c for c in chars if c not in "01")
            required_chars.append(secrets.choice(chars))
            
        if self.use_special:
            required_chars.append(secrets.choice(self.SPECIAL))
        
        # Fill remaining length with random characters
        remaining = length - len(required_chars)
        password = required_chars + [secrets.choice(charset) for _ in range(remaining)]
        
        # Shuffle to randomize positions
        secrets.SystemRandom().shuffle(password)
        
        return "".join(password)
    
    def calculate_strength(self, password: str) -> dict:
        """
        Calculate password strength.
        
        Args:
            password: Password to analyze
            
        Returns:
            Dictionary with strength metrics
        """
        length = len(password)
        
        has_lower = any(c in self.LOWERCASE for c in password)
        has_upper = any(c in self.UPPERCASE for c in password)
        has_digit = any(c in self.DIGITS for c in password)
        has_special = any(c in self.SPECIAL for c in password)
        
        # Calculate entropy
        charset_size = 0
        if has_lower:
            charset_size += 26
        if has_upper:
            charset_size += 26
        if has_digit:
            charset_size += 10
        if has_special:
            charset_size += len(self.SPECIAL)
        
        entropy = length * math.log2(charset_size) if charset_size > 0 else 0
        
        # Determine strength level
        if entropy < 28:
            level = "Очень слабый"
            color = "#ff4444"
        elif entropy < 36:
            level = "Слабый"
            color = "#ff8844"
        elif entropy < 60:
            level = "Средний"
            color = "#ffbb33"
        elif entropy < 80:
            level = "Сильный"
            color = "#99cc00"
        else:
            level = "Очень сильный"
            color = "#00C851"
        
        return {
            "length": length,
            "entropy": round(entropy, 1),
            "level": level,
            "color": color,
            "has_lowercase": has_lower,
            "has_uppercase": has_upper,
            "has_digits": has_digit,
            "has_special": has_special,
        }


# Singleton instance
password_generator = PasswordGenerator()
