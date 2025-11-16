# Animal Vision Simulator - Future Enhancements

## Current Status
✅ **Completed Features:**
- Camera capture functionality for real-time image acquisition
- Batch image conversion for 8 animal species
- UV/IR simulation for tetrachromatic and dichromatic vision
- Field of view distortion (barrel/pincushion effects)
- Color perception transformations via scientific color matrices
- Tetrachromatic vision support (4x4 color matrices for Chicken/Pigeon/Bee)
- Live preview with adjustable settings
- Fixed all critical bugs (Clear All crash, np import, matrix dimensions)

## Planned Enhancements

### 1. EXIF Metadata Integration 🎯 **High Priority**
**Goal:** Use image metadata to improve conversion accuracy

**Current Limitation:**
- All images are processed the same way regardless of capture conditions
- No consideration for original lighting, camera settings, or color profiles

**Proposed Implementation:**
```python
from PIL import Image
from PIL.ExifTags import TAGS

def extract_image_metadata(image_path):
    """Extract EXIF data from image."""
    img = Image.open(image_path)
    exif = img.getexif()
    
    metadata = {
        'iso': None,
        'exposure_time': None,
        'f_stop': None,
        'white_balance': None,
        'color_space': None,
        'flash_used': False,
        'time_of_day': None,
        'orientation': None
    }
    
    if exif:
        for tag_id, value in exif.items():
            tag = TAGS.get(tag_id, tag_id)
            if tag == 'ISOSpeedRatings':
                metadata['iso'] = value
            elif tag == 'ExposureTime':
                metadata['exposure_time'] = value
            elif tag == 'FNumber':
                metadata['f_stop'] = value
            # ... etc
    
    return metadata

def adjust_conversion_for_metadata(processor, metadata):
    """Adjust vision processing based on metadata."""
    # High ISO = more noise, simulate lower acuity
    if metadata['iso'] and metadata['iso'] > 1600:
        processor.acuity_reduction_factor *= 1.3
    
    # Flash used = artificial lighting, adjust color temperature
    if metadata['flash_used']:
        processor.color_temperature_shift = -200  # Cooler
    
    # Time of day affects light spectrum
    if metadata['time_of_day']:
        hour = metadata['time_of_day'].hour
        if hour < 6 or hour > 20:  # Dawn/dusk
            processor.enhance_warm_tones = True
```

**Benefits:**
- More accurate low-light conversions (cattle, cat night vision)
- Better handling of artificial vs. natural lighting
- Consideration of camera color space and white balance
- Orientation-aware processing

---

### 2. Direct IR/UV Camera Layer Mapping 🎯 **Medium Priority**
**Goal:** Support specialized cameras with actual IR/UV sensors for direct conversion

**Current Limitation:**
- UV/IR are simulated from RGB data (approximation only)
- No way to use real UV/IR sensor data if available

**Proposed Implementation:**

#### Hardware Support:
- **Full-spectrum modified cameras** (UV-Vis-IR sensitive)
- **Dual-camera systems** (RGB + IR/UV sensor)
- **Multi-spectral cameras** (separate bands for UV, Blue, Green, Red, IR)

#### File Format:
Create a custom multi-layer image format or use TIFF with separate channels:
```python
# Save multi-spectral capture
multi_spectral_image = {
    'uv': uv_channel,      # 300-400nm
    'blue': blue_channel,  # 450-495nm
    'green': green_channel,# 495-570nm
    'red': red_channel,    # 620-750nm
    'ir': ir_channel       # 750-1000nm
}

# Convert to TIFF with custom bands
from PIL import Image
import numpy as np

def save_multispectral(channels, filepath):
    """Save multi-spectral data as multi-page TIFF."""
    images = []
    for band_name, data in channels.items():
        img = Image.fromarray(data)
        img.info['band'] = band_name
        images.append(img)
    
    images[0].save(filepath, save_all=True, append_images=images[1:])

def load_multispectral(filepath):
    """Load multi-spectral TIFF."""
    img = Image.open(filepath)
    channels = {}
    for i in range(img.n_frames):
        img.seek(i)
        band = img.info.get('band', f'channel_{i}')
        channels[band] = np.array(img)
    return channels
```

#### Direct Conversion Logic:
```python
class DirectMultispectralProcessor(VisionProcessor):
    """Process images with actual UV/IR data."""
    
    def process_multispectral(self, channels: dict) -> Image.Image:
        """Convert multi-spectral capture to animal vision."""
        
        if self.profile.uv_sensitive:
            # Use ACTUAL UV data
            uv_data = channels.get('uv', None)
            if uv_data is not None:
                # Direct mapping: UV → perceived color
                # Bees: UV → Blue/Violet
                # Birds: UV → Enhanced color discrimination
                pass
        
        if self.profile.ir_sensitive:
            # Use ACTUAL IR data
            ir_data = channels.get('ir', None)
            if ir_data is not None:
                # Direct mapping: IR → perceived warmth
                pass
        
        # Combine with color vision matrix
        rgb = self._combine_spectral_bands(channels)
        return self.process_image(rgb)
```

**Camera Recommendations:**
1. **Entry Level:** Raspberry Pi HQ Camera (remove IR filter)
2. **Mid Range:** Full-spectrum modified DSLR (UV-Vis-IR)
3. **Professional:** Multi-spectral camera systems (Parrot Sequoia, MicaSense)

**Benefits:**
- 100% accurate UV/IR perception (not simulated)
- See actual flower patterns invisible to humans
- Detect heat signatures visible to IR-sensitive animals
- Scientific accuracy for research applications

---

### 3. Real-Time Video Processing 🎯 **Low Priority**
**Goal:** Process live video feed with animal vision filters

**Implementation:**
```python
def process_video_stream(self):
    """Apply animal vision to live camera feed."""
    cap = cv2.VideoCapture(0)
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Convert BGR to RGB
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(frame_rgb)
        
        # Apply vision transformation
        result = processor.process_image(img)
        
        # Display side-by-side
        display_comparison(frame_rgb, result)
```

---

### 4. Animal-Specific Scene Optimization 🎯 **Low Priority**
**Goal:** Optimize conversion based on scene content

**Examples:**
- **Flower scenes:** Enhance UV patterns (bees, birds)
- **Night scenes:** Boost low-light for cats, cattle
- **Motion scenes:** Emphasize motion blur for high-motion animals
- **Water scenes:** Adjust for underwater light refraction

---

## Implementation Priority

1. **EXIF Metadata** - Easiest to implement, immediate accuracy improvement
2. **Direct IR/UV** - Requires hardware but provides scientific accuracy
3. **Video Processing** - Fun demo feature but computationally intensive
4. **Scene Optimization** - Nice-to-have, requires ML scene detection

---

## Hardware Recommendations for Advanced Features

### Full-Spectrum Camera Conversion:
- Remove IR filter from DSLR or mirrorless camera
- Add UV-pass filter for UV band capture
- Cost: $200-500 for conversion service

### Dual-Camera Setup:
- **Camera 1:** Regular RGB (visible light)
- **Camera 2:** IR-modified (850nm or 950nm)
- Sync capture with hardware trigger
- Cost: $300-800

### Multi-Spectral Camera:
- Professional agricultural/scientific cameras
- Separate sensors for UV, Blue, Green, Red, IR
- Cost: $2,000-10,000+

---

## Development Roadmap

### Phase 1: Metadata Integration (1-2 weeks)
- [ ] EXIF extraction module
- [ ] Metadata-aware processing adjustments
- [ ] UI display of image metadata
- [ ] Smart defaults based on capture conditions

### Phase 2: Multi-Spectral Support (2-4 weeks)
- [ ] Multi-channel file format support
- [ ] Direct UV/IR mapping algorithms
- [ ] Camera calibration tools
- [ ] Scientific validation

### Phase 3: Advanced Features (4-8 weeks)
- [ ] Real-time video processing
- [ ] Scene detection and optimization
- [ ] Batch processing improvements
- [ ] Export formats (video, animated GIF)

---

## Contributing

Interested in implementing these features? Check out:
- `vision_processor.py` - Core image transformation engine
- `animal_profiles.py` - Animal vision specifications
- `vision_gui.py` - GUI application

Pull requests welcome! 🎨🐝🐦🐕🐈
