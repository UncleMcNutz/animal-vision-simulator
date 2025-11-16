"""
Multi-Spectral Image Processor - Alpha Feature

Supports loading and processing images with actual UV/IR channels
from specialized cameras (full-spectrum, multi-spectral).

Supported formats:
- Multi-page TIFF with separate spectral bands
- Custom .msi (Multi-Spectral Image) format
"""

import numpy as np
from PIL import Image
from typing import Dict, Optional, Tuple
import warnings

warnings.filterwarnings('ignore')


class MultiSpectralProcessor:
    """Process multi-spectral images with actual UV/IR data."""
    
    SUPPORTED_BANDS = ['uv', 'blue', 'green', 'red', 'ir']
    
    def __init__(self):
        self.channels = {}
        self.is_multispectral = False
    
    def load_multispectral(self, filepath: str) -> bool:
        """
        Load multi-spectral image from file.
        
        Supports:
        - Multi-page TIFF with band metadata
        - Custom formats (future)
        
        Returns True if successful, False otherwise.
        """
        try:
            img = Image.open(filepath)
            
            # Check if multi-page TIFF
            if hasattr(img, 'n_frames') and img.n_frames > 1:
                return self._load_tiff_multispectral(img)
            
            # Single image - treat as RGB
            self.channels = {
                'red': np.array(img.convert('RGB'))[:, :, 0],
                'green': np.array(img.convert('RGB'))[:, :, 1],
                'blue': np.array(img.convert('RGB'))[:, :, 2]
            }
            self.is_multispectral = False
            return True
            
        except Exception as e:
            print(f"Error loading multi-spectral image: {e}")
            return False
    
    def _load_tiff_multispectral(self, img: Image.Image) -> bool:
        """Load channels from multi-page TIFF."""
        try:
            self.channels = {}
            
            for i in range(img.n_frames):
                img.seek(i)
                
                # Try to get band name from metadata
                band_name = img.info.get('band', f'channel_{i}')
                
                # Normalize band name
                band_name = band_name.lower()
                if band_name in self.SUPPORTED_BANDS:
                    self.channels[band_name] = np.array(img)
            
            # Check if we have UV or IR (makes it truly multi-spectral)
            self.is_multispectral = ('uv' in self.channels or 'ir' in self.channels)
            
            return len(self.channels) > 0
            
        except Exception as e:
            print(f"Error parsing TIFF: {e}")
            return False
    
    def save_multispectral(self, channels: Dict[str, np.ndarray], filepath: str):
        """Save multi-spectral data as multi-page TIFF."""
        try:
            images = []
            
            for band_name, data in channels.items():
                # Ensure 2D array (grayscale per band)
                if len(data.shape) == 3:
                    data = np.mean(data, axis=2).astype(np.uint8)
                else:
                    data = data.astype(np.uint8)
                
                img = Image.fromarray(data)
                img.info['band'] = band_name
                images.append(img)
            
            if images:
                images[0].save(
                    filepath,
                    save_all=True,
                    append_images=images[1:],
                    compression='tiff_deflate'
                )
                return True
            return False
            
        except Exception as e:
            print(f"Error saving multi-spectral: {e}")
            return False
    
    def get_rgb_composite(self) -> Optional[np.ndarray]:
        """
        Create RGB composite from available channels.
        
        Returns RGB array (H, W, 3) or None if insufficient data.
        """
        if 'red' in self.channels and 'green' in self.channels and 'blue' in self.channels:
            h, w = self.channels['red'].shape
            rgb = np.zeros((h, w, 3), dtype=np.uint8)
            rgb[:, :, 0] = self.channels['red']
            rgb[:, :, 1] = self.channels['green']
            rgb[:, :, 2] = self.channels['blue']
            return rgb
        
        return None
    
    def apply_direct_uv_mapping(self, uv_channel: np.ndarray, 
                               rgb_array: np.ndarray,
                               profile_name: str) -> np.ndarray:
        """
        Apply ACTUAL UV data to RGB array based on animal profile.
        
        Args:
            uv_channel: UV sensor data (2D array)
            rgb_array: RGB image (H, W, 3)
            profile_name: Animal name for species-specific mapping
        
        Returns:
            Modified RGB array with UV contribution
        """
        result = rgb_array.copy().astype(np.float32) / 255.0
        uv_normalized = uv_channel.astype(np.float32) / 255.0
        
        # Species-specific UV mapping
        if profile_name.lower() in ['bee', 'honey bee']:
            # Bees see UV as blue-violet
            result[:, :, 2] += uv_normalized * 0.5  # Strong blue shift
            result[:, :, 0] += uv_normalized * 0.2  # Some red
            result[:, :, 1] += uv_normalized * 0.1  # Little green
        
        elif profile_name.lower() in ['chicken', 'pigeon']:
            # Birds see UV as enhanced color discrimination
            result[:, :, 2] += uv_normalized * 0.4  # Blue
            result[:, :, 0] += uv_normalized * 0.3  # Red
            result[:, :, 1] += uv_normalized * 0.2  # Green
        
        else:
            # Generic UV mapping
            result[:, :, 2] += uv_normalized * 0.3
            result[:, :, 0] += uv_normalized * 0.15
        
        return np.clip(result * 255, 0, 255).astype(np.uint8)
    
    def apply_direct_ir_mapping(self, ir_channel: np.ndarray,
                               rgb_array: np.ndarray,
                               profile_name: str) -> np.ndarray:
        """
        Apply ACTUAL IR data to RGB array.
        
        Args:
            ir_channel: IR sensor data (2D array)
            rgb_array: RGB image (H, W, 3)
            profile_name: Animal name
        
        Returns:
            Modified RGB array with IR contribution
        """
        result = rgb_array.copy().astype(np.float32) / 255.0
        ir_normalized = ir_channel.astype(np.float32) / 255.0
        
        # IR typically seen as warm/red tones
        result[:, :, 0] += ir_normalized * 0.4  # Red
        result[:, :, 1] += ir_normalized * 0.2  # Green
        result[:, :, 2] -= ir_normalized * 0.1  # Less blue
        
        return np.clip(result * 255, 0, 255).astype(np.uint8)
    
    def get_info(self) -> str:
        """Get information about loaded multi-spectral data."""
        if not self.channels:
            return "No channels loaded"
        
        info = []
        info.append(f"Channels: {', '.join(self.channels.keys())}")
        
        if self.is_multispectral:
            info.append("✓ True multi-spectral (UV/IR detected)")
        else:
            info.append("⚠ RGB only (simulated UV/IR)")
        
        if self.channels:
            h, w = list(self.channels.values())[0].shape
            info.append(f"Resolution: {w}x{h}")
        
        return " | ".join(info)


# Global instance
_multispectral_processor = MultiSpectralProcessor()


def load_multispectral(filepath: str) -> bool:
    """Load multi-spectral image."""
    return _multispectral_processor.load_multispectral(filepath)


def is_multispectral() -> bool:
    """Check if loaded image has UV/IR data."""
    return _multispectral_processor.is_multispectral


def get_channels() -> Dict[str, np.ndarray]:
    """Get loaded spectral channels."""
    return _multispectral_processor.channels


def get_info() -> str:
    """Get multi-spectral info."""
    return _multispectral_processor.get_info()
