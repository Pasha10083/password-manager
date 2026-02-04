"""
Script to create a desktop shortcut for Password Manager.
Run this once to create the shortcut.
"""

import os
import sys
from pathlib import Path


def create_icon():
    """Convert PNG to ICO format."""
    try:
        from PIL import Image
        
        # Path to the PNG icon
        png_path = Path(__file__).parent / "icon.png"
        ico_path = Path(__file__).parent / "icon.ico"
        
        if png_path.exists() and not ico_path.exists():
            img = Image.open(png_path)
            # Create multiple sizes for ICO
            img.save(ico_path, format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
            print(f"Created icon: {ico_path}")
        return ico_path
    except Exception as e:
        print(f"Could not create icon: {e}")
        return None


def create_shortcut():
    """Create a desktop shortcut for the password manager."""
    try:
        import winreg
        
        # Get desktop path
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, 
                             r"Software\Microsoft\Windows\CurrentVersion\Explorer\Shell Folders")
        desktop = winreg.QueryValueEx(key, "Desktop")[0]
        winreg.CloseKey(key)
        
        # Paths
        app_dir = Path(__file__).parent
        main_py = app_dir / "main.py"
        icon_path = create_icon()
        shortcut_path = Path(desktop) / "Password Manager.lnk"
        
        # Create VBS script to make shortcut
        vbs_content = f'''
Set oWS = WScript.CreateObject("WScript.Shell")
sLinkFile = "{shortcut_path}"
Set oLink = oWS.CreateShortcut(sLinkFile)
oLink.TargetPath = "pythonw.exe"
oLink.Arguments = """{main_py}"""
oLink.WorkingDirectory = "{app_dir}"
oLink.Description = "Password Manager - Secure password vault"
'''
        if icon_path and icon_path.exists():
            vbs_content += f'oLink.IconLocation = "{icon_path}"\n'
        
        vbs_content += '''oLink.Save
'''
        
        # Write and execute VBS
        vbs_path = app_dir / "create_shortcut.vbs"
        with open(vbs_path, "w") as f:
            f.write(vbs_content)
        
        os.system(f'cscript //nologo "{vbs_path}"')
        
        # Clean up VBS
        vbs_path.unlink()
        
        print(f"Shortcut created: {shortcut_path}")
        return True
        
    except Exception as e:
        print(f"Error creating shortcut: {e}")
        return False


if __name__ == "__main__":
    create_shortcut()
