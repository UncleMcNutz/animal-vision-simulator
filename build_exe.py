"""
Build Script for Animal Vision Simulator Standalone Executable

Creates a standalone .exe file using PyInstaller that includes:
- All Python dependencies
- Animal vision profiles
- GUI resources
- Alpha features (EXIF, multi-spectral)

Usage:
    python build_exe.py

Output:
    dist/AnimalVisionSimulator.exe
"""

import os
import sys
import subprocess
from pathlib import Path

# Build configuration
APP_NAME = "AnimalVisionSimulator"
VERSION = "1.0.0-alpha"
DESCRIPTION = "Simulate animal vision from human perspective"
ICON_FILE = None  # Set to .ico file path if available

def check_pyinstaller():
    """Check if PyInstaller is installed."""
    try:
        import PyInstaller
        print(f"✓ PyInstaller {PyInstaller.__version__} found")
        return True
    except ImportError:
        print("✗ PyInstaller not found")
        print("\nInstalling PyInstaller...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"])
        return True

def create_spec_file():
    """Create PyInstaller spec file with all resources."""
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('animal_profiles.py', '.'),
        ('vision_processor.py', '.'),
        ('vision_gui.py', '.'),
        ('metadata_processor.py', '.'),
        ('multispectral_processor.py', '.'),
        ('auto_dependency_installer.py', '.'),
        ('requirements.txt', '.'),
        ('README.md', '.'),
        ('FUTURE_ENHANCEMENTS.md', '.'),
    ],
    hiddenimports=[
        'PyQt6.QtCore',
        'PyQt6.QtGui',
        'PyQt6.QtWidgets',
        'PIL',
        'PIL.Image',
        'PIL.ImageEnhance',
        'PIL.ImageFilter',
        'PIL.ExifTags',
        'numpy',
        'cv2',
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{APP_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # GUI application
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon={repr(ICON_FILE) if ICON_FILE else 'None'},
)
'''
    
    spec_path = Path(f"{APP_NAME}.spec")
    spec_path.write_text(spec_content)
    print(f"✓ Created spec file: {spec_path}")
    return spec_path

def build_executable(spec_path):
    """Build executable using PyInstaller."""
    print("\n🔨 Building executable...")
    print("This may take several minutes...\n")
    
    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--clean",
        "--noconfirm",
        str(spec_path)
    ]
    
    result = subprocess.run(cmd)
    
    if result.returncode == 0:
        exe_path = Path("dist") / f"{APP_NAME}.exe"
        if exe_path.exists():
            size_mb = exe_path.stat().st_size / (1024 * 1024)
            print(f"\n✓ Build successful!")
            print(f"  Executable: {exe_path}")
            print(f"  Size: {size_mb:.1f} MB")
            return exe_path
        else:
            print(f"\n✗ Build completed but executable not found")
            return None
    else:
        print(f"\n✗ Build failed with error code {result.returncode}")
        return None

def test_executable(exe_path):
    """Test the built executable."""
    print(f"\n🧪 Testing executable...")
    print(f"  Launching: {exe_path}")
    print("  Close the application window to continue...\n")
    
    try:
        # Launch and wait
        subprocess.run([str(exe_path)])
        print("✓ Executable launched successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to launch: {e}")
        return False

def create_distribution():
    """Create distribution package with documentation."""
    print("\n📦 Creating distribution package...")
    
    dist_dir = Path("dist")
    docs_dir = dist_dir / "docs"
    docs_dir.mkdir(exist_ok=True)
    
    # Copy documentation
    for doc in ["README.md", "FUTURE_ENHANCEMENTS.md"]:
        if Path(doc).exists():
            import shutil
            shutil.copy(doc, docs_dir / doc)
            print(f"  ✓ Copied {doc}")
    
    # Create quick start guide
    quickstart = docs_dir / "QUICKSTART.txt"
    quickstart.write_text(f'''Animal Vision Simulator v{VERSION}
Quick Start Guide

1. LAUNCH
   - Double-click AnimalVisionSimulator.exe
   - No installation required!

2. BASIC USAGE
   a) Click "Add Images" to load photos
   b) OR click "Capture Camera" to use webcam
   c) Select animal from dropdown (Dog, Cat, Horse, etc.)
   d) Adjust settings if desired
   e) Click "Preview Current Image" to test
   f) Click "Convert Images" and choose output folder

3. FEATURES
   - Batch convert multiple images
   - 8 animal vision profiles
   - UV/IR simulation
   - Field of view distortion
   - Color perception changes

4. ALPHA FEATURES (Experimental)
   ✓ Use EXIF Metadata: Auto-adjusts for lighting
   ⚠ Multi-Spectral Mode: Requires UV/IR camera

5. SUPPORT
   - See README.md for detailed documentation
   - See FUTURE_ENHANCEMENTS.md for roadmap

6. CAMERA PERMISSIONS
   - First time: Windows may ask for camera access
   - Allow access to use camera capture feature

Enjoy exploring animal vision!
''', encoding='utf-8')
    print(f"  ✓ Created QUICKSTART.txt")
    
    print(f"\n✓ Distribution ready in: {dist_dir}")

def main():
    """Main build process."""
    print("=" * 60)
    print(f"Animal Vision Simulator - Build Script")
    print(f"Version: {VERSION}")
    print("=" * 60)
    
    # Check working directory
    if not Path("main.py").exists():
        print("✗ Error: main.py not found")
        print("  Please run this script from the animal_vision directory")
        return 1
    
    # Check dependencies
    print("\n📋 Checking dependencies...")
    if not check_pyinstaller():
        return 1
    
    # Create spec file
    print("\n📝 Creating build specification...")
    spec_path = create_spec_file()
    
    # Build executable
    exe_path = build_executable(spec_path)
    if not exe_path:
        return 1
    
    # Create distribution
    create_distribution()
    
    # Prompt for testing
    print("\n" + "=" * 60)
    test = input("Would you like to test the executable? (y/n): ")
    if test.lower() == 'y':
        test_executable(exe_path)
    
    print("\n" + "=" * 60)
    print("✓ Build complete!")
    print("\nNext steps:")
    print(f"  1. Test the application: dist\\{APP_NAME}.exe")
    print(f"  2. Share the entire 'dist' folder with users")
    print(f"  3. Users can run {APP_NAME}.exe directly")
    print("=" * 60)
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
