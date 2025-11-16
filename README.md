# Animal Vision Simulator

[![Python 3.13](https://img.shields.io/badge/python-3.13-blue.svg)](https://www.python.org/downloads/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-green.svg)](https://www.riverbankcomputing.com/software/pyqt/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Transform images to simulate how different animals perceive the world through their unique visual systems.

![Animal Vision Simulator](docs/screenshot.png)

## 🌟 Features

- **7 Animal Profiles**: Dog, Cat, Horse, Cattle, Pigeon, Chicken, Bee
- **Batch Processing**: Convert multiple images at once
- **Real-time Camera**: Capture from webcam
- **Live Preview**: See results before conversion
- **Alpha Features**: EXIF metadata support, multi-spectral imaging

## 🚀 Quick Start

### Download Standalone Executable (Windows)

1. Download the latest release
2. Extract the ZIP file
3. Run `AnimalVisionSimulator.exe`
4. No installation or Python required!

### Run from Source

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/animal-vision-simulator.git
cd animal-vision-simulator

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

## 📖 Usage

1. **Add Images**: Click "Add Images" or drag and drop
2. **Select Animal**: Choose from the dropdown menu
3. **Preview**: Click "Preview Current Image"
4. **Convert**: Click "Convert Images" and select output folder

### Camera Mode

1. Click "📷 Capture Camera"
2. Select animal profile
3. See real-time animal vision simulation

## 🦴 Supported Animals

| Animal | Vision Type | Key Features |
|--------|-------------|--------------|
| **Dog** | Dichromatic | Blue-yellow perception, limited red |
| **Cat** | Dichromatic | Enhanced low-light, motion detection |
| **Horse** | Dichromatic | 350° field of view, lateral placement |
| **Cattle** | Dichromatic | Panoramic vision, movement-sensitive |
| **Pigeon** | Tetrachromatic | UV vision, excellent color discrimination |
| **Chicken** | Tetrachromatic | UV sensitivity, high color range |
| **Bee** | Trichromatic | UV-blue-green, no red perception |

## 🔬 Scientific Accuracy

Based on peer-reviewed research:
- Cone cell sensitivity peaks
- Spectral response curves
- Field of view measurements
- Visual acuity data
- UV/IR perception studies

## 🧪 Alpha Features (Experimental)

### EXIF Metadata Support
- Auto-adjusts for lighting conditions
- Extracts ISO, exposure, white balance
- Time-of-day corrections

### Multi-Spectral Mode
- Requires UV/IR camera hardware
- Direct spectral band mapping
- Species-specific UV perception

## 💡 Practical Applications

### Animal Handlers & Farmers
- Test equipment for UV reflectivity
- Design animal-friendly environments
- Understand animal behavior responses

### Pet Owners
- Choose appropriate toy colors
- Create comfortable spaces
- Understand your pet's perspective

### Educators & Researchers
- Visual demonstrations
- Scientific illustrations
- Behavioral studies

## 🛠️ Technical Stack

- **Python 3.13**
- **PyQt6**: Modern GUI framework
- **Pillow (PIL)**: Image processing
- **NumPy**: Matrix operations
- **OpenCV**: Advanced transformations

## 📦 Building from Source

```bash
# Install build dependencies
pip install pyinstaller

# Build executable
cd animal_vision
python build_exe.py
```

The executable will be in `dist/AnimalVisionSimulator.exe`

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## 📄 License

MIT License - see [LICENSE](LICENSE) for details

## 🙏 Acknowledgments

- Vision science research community
- Animal perception studies
- Open-source image processing libraries

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/YOUR_USERNAME/animal-vision-simulator/issues)
- **Discussions**: [GitHub Discussions](https://github.com/YOUR_USERNAME/animal-vision-simulator/discussions)

## 🔮 Future Enhancements

- Additional animal profiles (reptiles, amphibians, fish)
- Real-time video mode
- VR/AR integration
- Mobile app version

---

Made with ❤️ for animal lovers and science enthusiasts
