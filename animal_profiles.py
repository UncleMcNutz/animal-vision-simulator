"""
Animal Vision Profiles

Scientific data for different animal visual systems including:
- Color perception (cone types and sensitivities)
- Field of view ranges
- UV/IR sensitivity
- Spatial resolution
- Motion detection characteristics
"""

from dataclasses import dataclass
from typing import Tuple, List


@dataclass
class VisionProfile:
    """Complete vision profile for an animal species."""
    name: str
    common_name: str
    
    # Color perception
    color_type: str  # dichromatic, trichromatic, tetrachromatic, monochromatic
    cone_peaks: List[int]  # Wavelength peaks in nanometers
    
    # Visual spectrum
    uv_sensitive: bool
    ir_sensitive: bool
    visible_range: Tuple[int, int]  # Min/max wavelength in nm
    
    # Field of view
    fov_horizontal: int  # Degrees
    fov_vertical: int  # Degrees
    binocular_overlap: int  # Degrees of overlap
    
    # Visual characteristics
    acuity_relative: float  # Relative to human (1.0)
    motion_sensitivity: float  # 0.0 to 1.0
    low_light_adaptation: float  # 0.0 to 1.0
    
    # Processing hints
    color_matrix: List[List[float]]  # RGB transformation matrix
    brightness_bias: float  # Brightness adjustment
    contrast_factor: float  # Contrast multiplier
    
    description: str


# Human baseline for comparison
HUMAN = VisionProfile(
    name="human",
    common_name="Human",
    color_type="trichromatic",
    cone_peaks=[420, 534, 564],  # S, M, L cones
    uv_sensitive=False,
    ir_sensitive=False,
    visible_range=(380, 750),
    fov_horizontal=210,
    fov_vertical=150,
    binocular_overlap=120,
    acuity_relative=1.0,
    motion_sensitivity=0.5,
    low_light_adaptation=0.5,
    color_matrix=[[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]],
    brightness_bias=0.0,
    contrast_factor=1.0,
    description="Standard human trichromatic vision with red, green, and blue perception."
)

# Domestic animals
DOG = VisionProfile(
    name="dog",
    common_name="Dog (Canis familiaris)",
    color_type="dichromatic",
    cone_peaks=[429, 555],  # Blue and yellow-green
    uv_sensitive=True,  # Dogs can see some UV
    ir_sensitive=False,
    visible_range=(320, 700),
    fov_horizontal=250,
    fov_vertical=180,
    binocular_overlap=80,
    acuity_relative=0.25,  # ~20/75 vision
    motion_sensitivity=0.8,  # Excellent motion detection
    low_light_adaptation=0.9,  # Superior night vision
    color_matrix=[
        [0.8, 0.2, 0.0],   # Blue channel (enhanced)
        [0.3, 0.6, 0.1],   # Yellow-green channel
        [0.1, 0.2, 0.0]    # Red appears very dim
    ],
    brightness_bias=-0.1,
    contrast_factor=1.2,
    description="Dichromatic vision (blue-yellow). Cannot distinguish red-green. Excellent motion detection and low-light vision. Some UV sensitivity."
)

CAT = VisionProfile(
    name="cat",
    common_name="Cat (Felis catus)",
    color_type="dichromatic",
    cone_peaks=[451, 561],  # Blue-violet and yellow-green
    uv_sensitive=True,
    ir_sensitive=False,
    visible_range=(320, 700),
    fov_horizontal=200,
    fov_vertical=180,
    binocular_overlap=140,
    acuity_relative=0.17,  # ~20/100 vision
    motion_sensitivity=0.9,
    low_light_adaptation=0.95,  # Exceptional night vision (6-8x better than humans)
    color_matrix=[
        [0.7, 0.3, 0.0],   # Blue-violet
        [0.2, 0.6, 0.2],   # Yellow-green
        [0.05, 0.15, 0.0]  # Red is nearly invisible
    ],
    brightness_bias=-0.15,
    contrast_factor=1.3,
    description="Limited dichromatic color vision. Exceptional night vision with tapetum lucidum. Strong UV sensitivity. Superior motion detection."
)

HORSE = VisionProfile(
    name="horse",
    common_name="Horse (Equus caballus)",
    color_type="dichromatic",
    cone_peaks=[428, 539],  # Blue and green
    uv_sensitive=False,
    ir_sensitive=False,
    visible_range=(380, 650),
    fov_horizontal=350,  # Nearly panoramic!
    fov_vertical=178,
    binocular_overlap=65,  # Small forward binocular zone
    acuity_relative=0.5,  # ~20/40 vision
    motion_sensitivity=0.85,  # Very sensitive to movement
    low_light_adaptation=0.7,
    color_matrix=[
        [0.75, 0.25, 0.0],  # Blue
        [0.2, 0.7, 0.1],    # Green-yellow
        [0.05, 0.2, 0.0]    # Red is dim
    ],
    brightness_bias=0.0,
    contrast_factor=1.1,
    description="Wide panoramic vision (350°) with small blind spot behind. Dichromatic color vision. Highly sensitive to motion and contrast."
)

CATTLE = VisionProfile(
    name="cattle",
    common_name="Cattle (Bos taurus)",
    color_type="dichromatic",
    cone_peaks=[440, 555],  # Blue and yellow-green
    uv_sensitive=False,
    ir_sensitive=False,
    visible_range=(380, 660),
    fov_horizontal=330,
    fov_vertical=180,
    binocular_overlap=50,
    acuity_relative=0.5,
    motion_sensitivity=0.9,  # Extremely sensitive to movement
    low_light_adaptation=0.6,
    color_matrix=[
        [0.8, 0.2, 0.0],
        [0.25, 0.65, 0.1],
        [0.05, 0.2, 0.0]
    ],
    brightness_bias=0.05,
    contrast_factor=1.2,
    description="Panoramic vision with small forward binocular zone. Cannot see red well. Extremely sensitive to movement and shadows."
)

# Birds
CHICKEN = VisionProfile(
    name="chicken",
    common_name="Chicken (Gallus domesticus)",
    color_type="tetrachromatic",
    cone_peaks=[415, 455, 508, 571],  # UV, Blue, Green, Red
    uv_sensitive=True,
    ir_sensitive=False,
    visible_range=(320, 700),
    fov_horizontal=300,
    fov_vertical=180,
    binocular_overlap=26,
    acuity_relative=2.0,  # Better than humans
    motion_sensitivity=0.9,
    low_light_adaptation=0.4,
    color_matrix=[
        [1.2, 0.0, 0.0, 0.3],   # UV + Red
        [0.0, 1.0, 0.2, 0.0],   # Blue
        [0.0, 0.2, 1.0, 0.0],   # Green
        [0.2, 0.0, 0.0, 0.9]    # Red
    ],
    brightness_bias=0.1,
    contrast_factor=1.4,
    description="Tetrachromatic vision with UV perception. Can see patterns invisible to humans. Wide field of view with limited binocular zone."
)

PIGEON = VisionProfile(
    name="pigeon",
    common_name="Pigeon (Columba livia)",
    color_type="tetrachromatic",
    cone_peaks=[370, 450, 545, 605],  # UV, Blue, Green, Red
    uv_sensitive=True,
    ir_sensitive=False,
    visible_range=(300, 700),
    fov_horizontal=340,
    fov_vertical=180,
    binocular_overlap=24,
    acuity_relative=2.5,
    motion_sensitivity=0.85,
    low_light_adaptation=0.5,
    color_matrix=[
        [1.3, 0.0, 0.0, 0.2],
        [0.0, 1.1, 0.1, 0.0],
        [0.0, 0.1, 1.1, 0.0],
        [0.1, 0.0, 0.0, 1.0]
    ],
    brightness_bias=0.1,
    contrast_factor=1.3,
    description="Excellent tetrachromatic color vision with strong UV sensitivity. Can discriminate subtle color differences. Wide panoramic view."
)

# Insects and other
BEE = VisionProfile(
    name="bee",
    common_name="Honey Bee (Apis mellifera)",
    color_type="trichromatic",
    cone_peaks=[344, 436, 556],  # UV, Blue, Green
    uv_sensitive=True,
    ir_sensitive=False,
    visible_range=(300, 650),  # Cannot see red!
    fov_horizontal=280,
    fov_vertical=200,
    binocular_overlap=30,
    acuity_relative=0.05,  # Very poor resolution
    motion_sensitivity=0.95,  # Excellent motion detection
    low_light_adaptation=0.3,
    color_matrix=[
        [1.5, 0.0, 0.0],   # UV (mapped to blue)
        [0.3, 1.2, 0.0],   # Blue
        [0.0, 0.3, 1.0]    # Green-yellow (red invisible)
    ],
    brightness_bias=0.15,
    contrast_factor=1.5,
    description="Trichromatic UV-Blue-Green vision. Cannot see red at all. Flowers appear dramatically different. Poor resolution but excellent motion detection."
)

# Collection of all profiles
ALL_PROFILES = {
    "human": HUMAN,
    "dog": DOG,
    "cat": CAT,
    "horse": HORSE,
    "cattle": CATTLE,
    "chicken": CHICKEN,
    "pigeon": PIGEON,
    "bee": BEE,
}


def get_profile(animal_name: str) -> VisionProfile:
    """Get vision profile by animal name."""
    return ALL_PROFILES.get(animal_name.lower(), HUMAN)


def list_animals() -> List[str]:
    """Get list of available animal names."""
    return [p.common_name for p in ALL_PROFILES.values()]
