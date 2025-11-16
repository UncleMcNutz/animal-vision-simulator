"""
Auto Dependency Installer

Automatically detects and installs missing Python dependencies when encountered.
Supports retry with uninstall/reinstall if dependency is corrupted.
"""

import subprocess
import sys
import importlib
from typing import List, Optional, Tuple


class DependencyInstaller:
    """Handles automatic dependency detection and installation."""
    
    # Map package names to their import names
    PACKAGE_IMPORT_MAP = {
        "Pillow": "PIL",
        "opencv-python": "cv2",
        "opencv-contrib-python": "cv2",
        "PyYAML": "yaml",
        "python-dateutil": "dateutil",
        "beautifulsoup4": "bs4",
        "scikit-learn": "sklearn",
        "scikit-image": "skimage",
        "PyQt6": "PyQt6",
        "PySide6": "PySide6",
    }
    
    def __init__(self):
        self.installed = set()
        self.failed = set()
    
    def install_dependency(self, package_name: str, module_name: Optional[str] = None,
                          retry_with_reinstall: bool = True) -> bool:
        """
        Install a Python package via pip.
        
        Args:
            package_name: Package name as it appears in pip (e.g., 'opencv-python>=4.8.0')
            module_name: Import name if different from package (e.g., 'cv2')
            retry_with_reinstall: If True, uninstall and reinstall on failure
        
        Returns:
            True if successful, False if failed
        """
        # Extract base package name for tracking (remove version specifiers and extras)
        base_package = package_name.split('>=')[0].split('==')[0].split('<')[0].split('>')[0].split('[')[0].strip()
        
        if module_name is None:
            # Use mapping if available, otherwise use base package name
            module_name = self.PACKAGE_IMPORT_MAP.get(base_package, base_package)
        
        # Check if already installed successfully
        if base_package in self.installed:
            print(f"✓ {base_package} already installed in this session")
            return True
        
        # Check if already failed
        if base_package in self.failed:
            print(f"✗ {base_package} already failed to install")
            return False
        
        # Try to import first (might already be installed)
        if self._check_import(module_name):
            print(f"✓ {base_package} ({module_name}) is already available")
            self.installed.add(base_package)
            return True
        
        print(f"📦 Installing {base_package}...")
        
        # Try installation with full package specification (includes version)
        success = self._pip_install(package_name)
        
        if success:
            # Verify installation
            if self._check_import(module_name):
                print(f"✓ {base_package} installed successfully")
                self.installed.add(base_package)
                return True
            else:
                print(f"⚠ {base_package} installed but cannot import {module_name}")
                
                # Try reinstall if enabled
                if retry_with_reinstall:
                    print(f"🔄 Attempting uninstall and reinstall...")
                    if self._pip_uninstall(base_package):
                        success = self._pip_install(package_name)
                        if success and self._check_import(module_name):
                            print(f"✓ {base_package} reinstalled successfully")
                            self.installed.add(base_package)
                            return True
                
                print(f"✗ {base_package} installation failed")
                self.failed.add(base_package)
                return False
        else:
            print(f"✗ Failed to install {base_package}")
            self.failed.add(base_package)
            return False
    
    def _check_import(self, module_name: str) -> bool:
        """Check if a module can be imported."""
        try:
            importlib.import_module(module_name)
            return True
        except ImportError:
            return False
    
    def _pip_install(self, package_name: str) -> bool:
        """Install package via pip."""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package_name],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            return result.returncode == 0
        except Exception as e:
            print(f"  Error during installation: {e}")
            return False
    
    def _pip_uninstall(self, package_name: str) -> bool:
        """Uninstall package via pip."""
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "uninstall", "-y", package_name],
                capture_output=True,
                text=True,
                timeout=60
            )
            return result.returncode == 0
        except Exception as e:
            print(f"  Error during uninstallation: {e}")
            return False
    
    def install_from_requirements(self, requirements_file: str) -> Tuple[int, int]:
        """
        Install all dependencies from a requirements.txt file.
        
        Returns:
            (successful_count, total_count)
        """
        print(f"\n📋 Installing dependencies from {requirements_file}...")
        
        try:
            with open(requirements_file, 'r') as f:
                lines = f.readlines()
        except FileNotFoundError:
            print(f"✗ Requirements file not found: {requirements_file}")
            return (0, 0)
        
        packages = []
        for line in lines:
            line = line.strip()
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue
            
            # Extract package name (before version specifier)
            package = line.split('>=')[0].split('==')[0].split('<')[0].split('>')[0].strip()
            # Handle package extras like 'package[extra]'
            base_package = package.split('[')[0].strip()
            packages.append((base_package, line))  # Store base package name and full line
        
        successful = 0
        total = len(packages)
        
        for base_package, full_spec in packages:
            # Get import name from mapping, default to base package name
            import_name = self.PACKAGE_IMPORT_MAP.get(base_package, base_package)
            # Use full specification for installation (includes version and extras)
            if self.install_dependency(full_spec, import_name):
                successful += 1
        
        print(f"\n📊 Installation Summary: {successful}/{total} packages installed")
        return (successful, total)
    
    def ensure_dependencies(self, dependencies: List[Tuple[str, Optional[str]]]) -> bool:
        """
        Ensure a list of dependencies are installed.
        
        Args:
            dependencies: List of (package_name, import_name) tuples
        
        Returns:
            True if all installed successfully
        """
        all_success = True
        for package_name, import_name in dependencies:
            if not self.install_dependency(package_name, import_name):
                all_success = False
        return all_success


# Global installer instance
_installer = DependencyInstaller()


def ensure_dependency(package_name: str, module_name: Optional[str] = None) -> bool:
    """
    Convenience function to ensure a single dependency is installed.
    
    Args:
        package_name: Package name for pip (e.g., 'opencv-python')
        module_name: Import name if different (e.g., 'cv2')
    
    Returns:
        True if available/installed
    """
    return _installer.install_dependency(package_name, module_name)


def ensure_dependencies_from_file(requirements_file: str) -> bool:
    """
    Install all dependencies from requirements.txt file.
    
    Returns:
        True if all installed successfully
    """
    successful, total = _installer.install_from_requirements(requirements_file)
    return successful == total


def ensure_multiple_dependencies(dependencies: List[Tuple[str, Optional[str]]]) -> bool:
    """
    Ensure multiple dependencies are installed.
    
    Args:
        dependencies: List of (package_name, import_name) tuples
    
    Returns:
        True if all installed successfully
    """
    return _installer.ensure_dependencies(dependencies)


if __name__ == "__main__":
    # Test the installer
    print("Testing Auto Dependency Installer\n")
    
    # Test single package
    ensure_dependency("numpy")
    
    # Test package with different import name
    ensure_dependency("opencv-python", "cv2")
    
    # Test multiple packages
    ensure_multiple_dependencies([
        ("Pillow", "PIL"),
        ("PyQt6", "PyQt6"),
    ])
