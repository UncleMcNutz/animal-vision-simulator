"""
Animal Vision Simulator - Main Entry Point
"""

import sys
import os

# Auto-install dependencies if missing
print("🔍 Checking dependencies...")
from auto_dependency_installer import ensure_dependencies_from_file

requirements_file = os.path.join(os.path.dirname(__file__), 'requirements.txt')
if os.path.exists(requirements_file):
    if not ensure_dependencies_from_file(requirements_file):
        print("\n⚠ Some dependencies failed to install. The application may not work correctly.")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)
else:
    print("⚠ No requirements.txt found, attempting to load anyway...")

print("\n✓ Dependencies ready, launching application...\n")

from PyQt6.QtWidgets import QApplication  # type: ignore
from vision_gui import AnimalVisionGUI


def main():
    """Launch the Animal Vision Simulator."""
    app = QApplication(sys.argv)
    app.setApplicationName("Animal Vision Simulator")
    
    window = AnimalVisionGUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
