"""
EXIF Metadata Processor - Alpha Feature

Extracts image metadata to improve conversion accuracy based on:
- Lighting conditions (ISO, exposure time)
- Camera settings (white balance, color space)
- Capture environment (flash, time of day)
"""

from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from datetime import datetime
from typing import Dict, Optional, Any
import warnings

warnings.filterwarnings('ignore')  # Suppress PIL warnings


class MetadataProcessor:
    """Extract and process EXIF metadata for vision adjustments."""
    
    def __init__(self):
        self.metadata = {}
    
    def extract_metadata(self, image_path: str) -> Dict[str, Any]:
        """
        Extract EXIF data from image.
        
        Returns dictionary with:
        - iso: ISO speed rating
        - exposure_time: Shutter speed
        - f_stop: Aperture value
        - white_balance: Auto/Manual
        - flash_used: Boolean
        - time_of_day: DateTime if available
        - color_space: sRGB/AdobeRGB/etc
        - orientation: Image rotation
        """
        try:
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
                'orientation': 1,
                'has_metadata': False
            }
            
            if exif:
                metadata['has_metadata'] = True
                
                for tag_id, value in exif.items():
                    tag = TAGS.get(tag_id, tag_id)
                    
                    if tag == 'ISOSpeedRatings':
                        metadata['iso'] = value
                    elif tag == 'ExposureTime':
                        # Convert fraction to float
                        if isinstance(value, tuple):
                            metadata['exposure_time'] = value[0] / value[1]
                        else:
                            metadata['exposure_time'] = float(value)
                    elif tag == 'FNumber':
                        if isinstance(value, tuple):
                            metadata['f_stop'] = value[0] / value[1]
                        else:
                            metadata['f_stop'] = float(value)
                    elif tag == 'WhiteBalance':
                        metadata['white_balance'] = 'Manual' if value == 1 else 'Auto'
                    elif tag == 'ColorSpace':
                        metadata['color_space'] = 'sRGB' if value == 1 else 'AdobeRGB'
                    elif tag == 'Flash':
                        # Flash fired if bit 0 is set
                        metadata['flash_used'] = bool(value & 0x1)
                    elif tag == 'DateTimeOriginal' or tag == 'DateTime':
                        try:
                            metadata['time_of_day'] = datetime.strptime(
                                str(value), '%Y:%m:%d %H:%M:%S'
                            )
                        except:
                            pass
                    elif tag == 'Orientation':
                        metadata['orientation'] = int(value)
            
            self.metadata = metadata
            return metadata
            
        except Exception as e:
            return {
                'iso': None,
                'exposure_time': None,
                'f_stop': None,
                'white_balance': None,
                'color_space': None,
                'flash_used': False,
                'time_of_day': None,
                'orientation': 1,
                'has_metadata': False,
                'error': str(e)
            }
    
    def get_lighting_adjustments(self, metadata: Dict[str, Any]) -> Dict[str, float]:
        """
        Calculate vision adjustment factors based on metadata.
        
        Returns:
        - brightness_adjust: -1.0 to 1.0
        - contrast_adjust: 0.5 to 1.5
        - acuity_reduction: 1.0 to 2.0 (multiplier)
        - color_temp_shift: -500 to 500 (Kelvin)
        """
        adjustments = {
            'brightness_adjust': 0.0,
            'contrast_adjust': 1.0,
            'acuity_reduction': 1.0,
            'color_temp_shift': 0,
            'explanation': []
        }
        
        if not metadata.get('has_metadata'):
            adjustments['explanation'].append("No EXIF data - using defaults")
            return adjustments
        
        # High ISO = noisy image, reduce acuity
        if metadata.get('iso'):
            iso = metadata['iso']
            if iso > 1600:
                adjustments['acuity_reduction'] = 1.0 + (iso - 1600) / 3200
                adjustments['explanation'].append(f"High ISO ({iso}) - reduced acuity")
            elif iso > 800:
                adjustments['acuity_reduction'] = 1.0 + (iso - 800) / 6400
                adjustments['explanation'].append(f"Medium ISO ({iso}) - slight acuity reduction")
        
        # Long exposure = motion blur potential
        if metadata.get('exposure_time'):
            exp = metadata['exposure_time']
            if exp > 0.1:  # 1/10 second or slower
                adjustments['acuity_reduction'] *= 1.2
                adjustments['explanation'].append(f"Long exposure ({exp:.3f}s) - motion blur")
        
        # Flash used = artificial lighting
        if metadata.get('flash_used'):
            adjustments['color_temp_shift'] = -200  # Cooler color
            adjustments['contrast_adjust'] = 1.1  # Slightly more contrast
            adjustments['explanation'].append("Flash used - cooler color temperature")
        
        # Time of day affects natural light spectrum
        if metadata.get('time_of_day'):
            hour = metadata['time_of_day'].hour
            if hour < 6 or hour > 20:  # Dawn/dusk/night
                adjustments['brightness_adjust'] = -0.1
                adjustments['color_temp_shift'] += 200  # Warmer
                adjustments['explanation'].append(f"Low-light time ({hour}:00) - warmer tones")
            elif 11 <= hour <= 14:  # Bright midday
                adjustments['brightness_adjust'] = 0.1
                adjustments['contrast_adjust'] = 1.1
                adjustments['explanation'].append("Bright daylight - enhanced contrast")
        
        return adjustments
    
    def get_metadata_summary(self, metadata: Dict[str, Any]) -> str:
        """Generate human-readable metadata summary."""
        if not metadata.get('has_metadata'):
            return "No EXIF metadata available"
        
        lines = []
        
        if metadata.get('iso'):
            lines.append(f"ISO: {metadata['iso']}")
        
        if metadata.get('exposure_time'):
            exp = metadata['exposure_time']
            if exp < 1:
                lines.append(f"Exposure: 1/{int(1/exp)}s")
            else:
                lines.append(f"Exposure: {exp:.2f}s")
        
        if metadata.get('f_stop'):
            lines.append(f"Aperture: f/{metadata['f_stop']:.1f}")
        
        if metadata.get('flash_used'):
            lines.append("Flash: Fired")
        
        if metadata.get('time_of_day'):
            lines.append(f"Time: {metadata['time_of_day'].strftime('%H:%M')}")
        
        if metadata.get('color_space'):
            lines.append(f"Color Space: {metadata['color_space']}")
        
        return " | ".join(lines) if lines else "Limited metadata"


# Global instance
_metadata_processor = MetadataProcessor()


def extract_metadata(image_path: str) -> Dict[str, Any]:
    """Extract EXIF metadata from image."""
    return _metadata_processor.extract_metadata(image_path)


def get_lighting_adjustments(metadata: Dict[str, Any]) -> Dict[str, float]:
    """Get vision adjustment factors from metadata."""
    return _metadata_processor.get_lighting_adjustments(metadata)


def get_metadata_summary(metadata: Dict[str, Any]) -> str:
    """Get human-readable metadata summary."""
    return _metadata_processor.get_metadata_summary(metadata)
