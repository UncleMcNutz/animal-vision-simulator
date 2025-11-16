# Animal Vision Simulator

A GUI-based image converter that simulates how different animals perceive the world through their unique visual systems.

## Purpose

This tool helps understand what animals see by simulating:
- Field of view distortions (wide angle, panoramic, narrow)
- Color perception differences (dichromatic, trichromatic, tetrachromatic)
- Ultraviolet (UV) light visibility
- Infrared (IR) light perception
- Localized color corrections
- Point vector distortion mapping

**Practical Use Case:** Avoid accidentally startling animals by understanding how everyday objects (PVC pipes, shepherd's rods, clothing) appear in their visual spectrum, especially UV-reflective materials that are invisible to human eyes.

## Features

- **Batch Processing:** Load multiple images for conversion
- **Animal Presets:** Pre-configured vision profiles for common animals
- **Custom Settings:** Fine-tune color, hue, gradients, and distortions
- **Metadata Support:** Uses image EXIF data when available
- **Output Management:** Preview and save converted images

## Supported Vision Types

### Mammals
- **Dogs:** Dichromatic (blue-yellow), UV-insensitive
- **Cats:** Low-light adapted, limited color vision
- **Horses:** Wide FOV (350°), dichromatic
- **Cattle:** Panoramic vision, sensitive to movement

### Birds
- **Chickens:** Tetrachromatic (sees UV), high color sensitivity
- **Pigeons:** UV vision, excellent color discrimination

### Other
- **Bees:** Trichromatic (UV-blue-green), no red perception

**Note:** Currently supports 7 animal profiles: Dog, Cat, Horse, Cattle (Cow), Pigeon, Chicken, and Bee.

## Technology Stack

- **Python 3.13**
- **PyQt6:** GUI framework
- **Pillow (PIL):** Image processing
- **NumPy:** Numerical operations
- **OpenCV:** Advanced image transformations

## File Structure

```
animal_vision/
├── README.md              # This file
├── main.py                # Entry point
├── vision_gui.py          # Main GUI application
├── vision_processor.py    # Image processing engine
├── animal_profiles.py     # Vision profiles for different animals
├── requirements.txt       # Python dependencies
└── examples/              # Sample images and outputs
```

## Installation

```bash
# Install dependencies (auto-installed on first run)
pip install -r requirements.txt

# Or run directly - dependencies will auto-install
python main.py
```

## Usage

### Basic Workflow:
1. **Launch:** `python main.py` (dependencies auto-install if missing)
2. **Add Images:** 
   - Click "Add Images" to load files from disk
   - Click "📷 Capture Camera" to take photo with webcam
3. **Select Animal:** Choose from dropdown (Dog, Cat, Horse, Cattle, Chicken, Pigeon, Bee, Human)
4. **Adjust Settings:** 
   - Enable/disable color, FOV, UV transformations
   - Fine-tune brightness, contrast, hue
5. **Preview:** Click "Preview Current Image" to see result before batch conversion
6. **Convert:** Select output directory and click "Convert Images"
7. **View Results:** Check output in preview panel or open folder

### Camera Capture:
- Captures image from default camera (webcam)
- Saves to temp directory
- Automatically adds to input list
- Useful for testing objects/clothing for UV reflection

### Batch Processing:
- Add multiple images at once
- All use same animal profile and settings
- Progress bar shows conversion status
- Results saved with animal name prefix

## Settings

- **Enable Color Transform:** Apply color perception changes (dichromatic, tetrachromatic)
- **Enable FOV Distortion:** Apply field of view warping (barrel/pincushion)
- **Enable UV Simulation:** Show UV-reflective objects
- **Brightness:** -1.0 to 1.0 (darkens/lightens image)
- **Contrast:** 0.0 to 2.0 (reduces/enhances contrast)
- **Hue Shift:** -180° to 180° (rotates color wheel)

## Known Issues (FIXED ✓)

All critical bugs have been resolved:
- ✓ **Fixed:** "Clear All" crash - now properly clears both input/output lists
- ✓ **Fixed:** Preview error "np is not defined" - added numpy import
- ✓ **Fixed:** Chicken/Pigeon conversion error - fixed tetrachromatic matrix dimensions
- ✓ **Fixed:** Camera capture added
- ✓ **Fixed:** Method naming mismatches

Run `python test_fixes.py` to verify all fixes are working.

## Future Enhancements

See `FUTURE_ENHANCEMENTS.md` for detailed roadmap:
- EXIF metadata integration for accurate lighting adjustments
- Direct IR/UV camera layer mapping (multi-spectral cameras)
- Real-time video processing
- Scene-aware optimization

## Practical Applications

### For Animal Handlers:
- Test clothing/equipment for UV reflection before use with animals
- Understand why animals react to certain colors/objects
- Design animal-friendly environments

### For Farmers:
- Check fencing and structures for visual stress factors
- Test UV-reflective materials in barns/stables
- Design better livestock handling facilities

### For Pet Owners:
- Understand your pet's color perception
- Test toys and accessories
- Create visually comfortable spaces

### For Researchers:
- Visualize animal perspective in field studies
- Educational demonstrations
- Scientific illustration

---

**Note:** This is a simulation tool based on scientific research but may not perfectly replicate actual animal vision. Simulations are approximations based on cone sensitivities, spectral ranges, and field of view studies. Use for educational and practical awareness purposes.

For truly accurate UV/IR perception, consider using specialized cameras (see FUTURE_ENHANCEMENTS.md).
