# Building the Standalone Executable

## Quick Start

**Option 1: From utilities directory (easiest)**
```bash
python build_animal_vision.py
```

**Option 2: From animal_vision directory**
```bash
cd animal_vision
python build_exe.py
```

That's it! The script will:
1. Install PyInstaller if needed
2. Create the build specification
3. Build the executable
4. Package everything for distribution

## What You Get

```
dist/
├── AnimalVisionSimulator.exe    ← Main executable (~180MB)
└── docs/
    ├── README.md
    ├── FUTURE_ENHANCEMENTS.md
    └── QUICKSTART.txt
```

## Requirements

- Python 3.11+
- All project dependencies installed (auto-checked)
- ~500MB free disk space for build process
- ~200MB for final distribution

## Build Options

### Custom Icon
Edit `build_exe.py` before building:
```python
ICON_FILE = "path/to/your/icon.ico"
```

### Custom Name
```python
APP_NAME = "YourAppName"
```

### Custom Version
```python
VERSION = "1.0.0"
```

## Troubleshooting

### Build fails: "PyInstaller not found"
The script auto-installs it, but you can manually install:
```bash
pip install pyinstaller
```

### Build fails: "Module not found"
Make sure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Executable won't start
1. Try from command line to see errors:
   ```bash
   dist\AnimalVisionSimulator.exe
   ```
2. Check Windows Defender didn't quarantine it
3. Try building with `console=True` for debug info

### Executable is too large
This is normal! It includes:
- Python runtime (~50MB)
- PyQt6 (~80MB)
- OpenCV (~40MB)
- NumPy (~20MB)
- PIL (~10MB)

To reduce size:
- UPX compression is already enabled
- Consider using PyInstaller's `--onedir` mode
- Remove unused features from code

### Camera doesn't work in exe
Make sure:
- Camera works in Python version first
- Windows has camera permissions enabled
- No other app is using the camera

## Testing the Executable

After building, test these features:

### Basic Tests
- [ ] Application launches
- [ ] UI displays correctly
- [ ] Can select animals from dropdown

### Image Processing Tests
- [ ] Load image files
- [ ] Preview displays
- [ ] Convert works for all animals
- [ ] Output files created

### Camera Tests
- [ ] Camera capture button works
- [ ] Image captured successfully
- [ ] Captured image appears in list

### Alpha Features Tests
- [ ] EXIF metadata checkbox visible
- [ ] Multi-spectral checkbox visible
- [ ] Conversion with metadata works (if image has EXIF)

## Distribution

### Method 1: ZIP File (Easiest)
```bash
# Create zip of dist folder
Compress-Archive -Path dist\* -DestinationPath AnimalVisionSimulator.zip
```

Share the ZIP file. Users extract and run the .exe.

### Method 2: Installer (Professional)
Use Inno Setup (free):
1. Download from https://jrsoftware.org/isinfo.php
2. Create installer script
3. Build installer.exe

### Method 3: Direct Share
Share the entire `dist/` folder via:
- Cloud storage (Google Drive, Dropbox)
- USB drive
- Network share

## File Size Reference

| Component | Size |
|-----------|------|
| Python runtime | ~50 MB |
| PyQt6 | ~80 MB |
| OpenCV | ~40 MB |
| NumPy | ~20 MB |
| PIL | ~10 MB |
| App code | ~5 MB |
| **Total** | **~205 MB** |

## Advanced: Installer with Inno Setup

Create `installer.iss`:

```ini
[Setup]
AppName=Animal Vision Simulator
AppVersion=1.0.0
DefaultDirName={pf}\AnimalVisionSimulator
DefaultGroupName=Animal Vision Simulator
OutputDir=installer
OutputBaseFilename=AnimalVisionSimulator_Setup

[Files]
Source: "dist\AnimalVisionSimulator.exe"; DestDir: "{app}"
Source: "dist\docs\*"; DestDir: "{app}\docs"

[Icons]
Name: "{group}\Animal Vision Simulator"; Filename: "{app}\AnimalVisionSimulator.exe"
Name: "{commondesktop}\Animal Vision Simulator"; Filename: "{app}\AnimalVisionSimulator.exe"
```

Compile with Inno Setup Compiler.

## Performance Tips

### Faster Builds
- Use `--noconfirm` (already in script)
- Keep build folder between builds
- Don't clean unless needed

### Smaller Size
- Remove unused animal profiles
- Disable alpha features in code
- Use `--onedir` instead of `--onefile`

### Faster Startup
- `--onedir` mode (creates folder with files)
- Disable UPX for faster startup: `upx=False`
- Remove debug code

## Platform Notes

### Windows
- Builds on Windows work best
- May need Visual C++ Redistributable
- Windows Defender may scan on first run

### Cross-Platform
PyInstaller builds for current OS only:
- Windows .exe on Windows
- macOS .app on macOS
- Linux binary on Linux

To support all platforms, build on each OS separately.

## Support

### Common Issues

**Q: Antivirus flags the exe**
A: This is common with PyInstaller. The exe is safe. Submit to antivirus company for whitelisting.

**Q: Exe won't run on other computers**
A: Make sure they have Windows 10+ and Visual C++ Redistributable 2015+.

**Q: Camera permission error**
A: User needs to grant camera access in Windows Settings → Privacy → Camera.

**Q: Missing DLL error**
A: Include DLL in PyInstaller spec file or install Visual C++ Redistributable.

## Ready to Build?

**From utilities directory:**
```bash
# Run the helper script
python build_animal_vision.py

# Test it
animal_vision\dist\AnimalVisionSimulator.exe

# Share the dist folder
```

**Or from animal_vision directory:**
```bash
# Change to animal_vision directory
cd animal_vision

# Run the build
python build_exe.py

# Test it
dist\AnimalVisionSimulator.exe

# Share the dist folder
```

Good luck! 🚀
