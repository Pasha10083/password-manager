# Password Manager

A secure desktop password manager built with Python and PyQt6.

## Features
- **AES-256 Encryption**: Securely store your passwords locally.
- **Master Password**: Access all your credentials with one strong master password.
- **Password Generator**: Create strong, random passwords.
- **Local Storage**: Your data never leaves your computer.
- **User-friendly GUI**: Easy to use interface built with PyQt6.

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/Pasha10083/password-manager.git
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Security Note
This project uses a `.gitignore` file to ensure that your local database (`data/` folder) is **never** uploaded to GitHub. Your actual passwords stay private and local to your machine.
