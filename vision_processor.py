"""
Vision Processor - Image transformation engine

Applies vision profile transformations to images including:
- Color space conversions
- UV/IR simulation
- Field of view distortions
- Localized color corrections
- Point vector distortions
"""

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from typing import Tuple, Optional
import cv2

from animal_profiles import VisionProfile


class VisionProcessor:
    """Process images to simulate animal vision."""
    
    def __init__(self, profile: VisionProfile):
        self.profile = profile
    
    def process_image(self, image: Image.Image, 
                     enable_color: bool = True,
                     enable_fov: bool = True,
                     enable_uv: bool = True,
                     brightness_adjust: float = 0.0,
                     contrast_adjust: float = 1.0,
                     hue_shift: int = 0) -> Image.Image:
        """
        Apply complete vision transformation to image.
        
        Args:
            image: Input PIL Image
            enable_color: Apply color perception changes
            enable_fov: Apply field of view distortion
            enable_uv: Simulate UV/IR perception
            brightness_adjust: Additional brightness adjustment (-1.0 to 1.0)
            contrast_adjust: Additional contrast multiplier (0.0 to 2.0)
            hue_shift: Hue rotation in degrees (-180 to 180)
        
        Returns:
            Transformed PIL Image
        """
        # Convert to numpy array for processing
        img_array = np.array(image.convert('RGB'), dtype=np.float32) / 255.0
        
        # Apply UV/IR simulation first (affects color channels)
        if enable_uv and (self.profile.uv_sensitive or self.profile.ir_sensitive):
            img_array = self._simulate_extended_spectrum(img_array)
        
        # Apply color perception transformation
        if enable_color:
            img_array = self._apply_color_transform(img_array)
        
        # Apply brightness and contrast
        img_array = self._adjust_brightness_contrast(
            img_array, 
            self.profile.brightness_bias + brightness_adjust,
            self.profile.contrast_factor * contrast_adjust
        )
        
        # Clip to valid range
        img_array = np.clip(img_array, 0.0, 1.0)
        
        # Convert back to PIL Image
        result = Image.fromarray((img_array * 255).astype(np.uint8))
        
        # Apply hue shift if needed
        if hue_shift != 0:
            result = self._apply_hue_shift(result, hue_shift)
        
        # Apply FOV distortion
        if enable_fov and self.profile.fov_horizontal != 210:  # Different from human
            result = self._apply_fov_distortion(result)
        
        # Apply acuity reduction if needed
        if self.profile.acuity_relative < 1.0:
            result = self._reduce_acuity(result, self.profile.acuity_relative)
        
        return result
    
    def _simulate_extended_spectrum(self, img_array: np.ndarray) -> np.ndarray:
        """
        Simulate UV and IR perception.
        
        UV-sensitive animals see patterns invisible to humans.
        This simulates by enhancing blue channel and adding synthetic UV.
        """
        result = img_array.copy()
        
        if self.profile.uv_sensitive:
            # Simulate UV by enhancing blue channel and mixing with brightness
            # Real UV would show different patterns, but we approximate
            uv_channel = (img_array[:, :, 2] * 0.7 + np.mean(img_array, axis=2) * 0.3)
            
            # UV appears as enhanced blue-violet
            result[:, :, 0] = np.clip(result[:, :, 0] + uv_channel * 0.3, 0, 1)  # More blue
            result[:, :, 2] = np.clip(result[:, :, 2] * 0.7, 0, 1)  # Less red
        
        if self.profile.ir_sensitive:
            # Simulate IR by enhancing red channel and warm tones
            ir_channel = img_array[:, :, 0] * 0.6 + np.mean(img_array, axis=2) * 0.4
            result[:, :, 0] = np.clip(result[:, :, 0] + ir_channel * 0.2, 0, 1)
        
        return result
    
    def _apply_color_transform(self, img_array: np.ndarray) -> np.ndarray:
        """Apply color perception matrix transformation."""
        h, w, c = img_array.shape
        
        # Reshape for matrix multiplication
        pixels = img_array.reshape(-1, 3)
        
        # Get color matrix
        matrix = np.array(self.profile.color_matrix)
        
        # Handle different matrix sizes (3x3 for trichromatic, 4x4 for tetrachromatic)
        if matrix.shape[0] == 4 and matrix.shape[1] == 4:
            # Tetrachromatic: Extract RGB transformation from 4x4 matrix
            # Use top-left 3x3 for RGB, 4th column for UV contribution
            rgb_matrix = matrix[:3, :3]  # 3x3 RGB to RGB
            uv_contrib = matrix[:3, 3:4]  # UV contribution to RGB
            
            # Apply RGB transformation
            transformed = np.dot(pixels, rgb_matrix.T)
            
            # Add UV contribution (simulated as combined RGB signal)
            uv_signal = np.mean(pixels, axis=1, keepdims=True) * 0.3  # Approximate UV
            transformed += np.dot(uv_signal, uv_contrib.T)
        elif matrix.shape[0] >= 3 and matrix.shape[1] == 3:
            # Trichromatic: Use first 3 rows for RGB
            matrix = matrix[:3, :3]
            transformed = np.dot(pixels, matrix.T)
        else:
            # Fallback: identity transform
            transformed = pixels
        
        # Reshape back
        result = transformed.reshape(h, w, 3)
        
        return result
    
    def _adjust_brightness_contrast(self, img_array: np.ndarray, 
                                   brightness: float, 
                                   contrast: float) -> np.ndarray:
        """
        Adjust brightness and contrast.
        
        Args:
            brightness: -1.0 (black) to 1.0 (white)
            contrast: 0.0 (gray) to 2.0+ (high contrast)
        """
        # Apply contrast first (around midpoint)
        result = (img_array - 0.5) * contrast + 0.5
        
        # Apply brightness
        result = result + brightness
        
        return result
    
    def _apply_hue_shift(self, image: Image.Image, degrees: int) -> Image.Image:
        """Rotate hue by specified degrees."""
        # Convert to HSV
        hsv = image.convert('HSV')
        h, s, v = hsv.split()
        
        # Shift hue
        h_array = np.array(h, dtype=np.int16)
        h_array = (h_array + degrees * 255 // 360) % 256
        h = Image.fromarray(h_array.astype(np.uint8), mode='L')
        
        # Merge back
        result = Image.merge('HSV', (h, s, v))
        return result.convert('RGB')
    
    def _apply_fov_distortion(self, image: Image.Image) -> Image.Image:
        """
        Apply field of view distortion.
        
        - Wide FOV (>210°): Barrel distortion (fisheye effect)
        - Narrow FOV (<210°): Pincushion distortion
        """
        fov_diff = self.profile.fov_horizontal - 210  # Difference from human
        
        if abs(fov_diff) < 10:
            return image  # Too small to matter
        
        # Convert to OpenCV format
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        h, w = img_cv.shape[:2]
        
        # Calculate distortion strength
        k1 = fov_diff / 1000.0  # Barrel/pincushion strength
        
        # Camera matrix (simplified)
        camera_matrix = np.array([
            [w, 0, w/2],
            [0, h, h/2],
            [0, 0, 1]
        ], dtype=np.float32)
        
        # Distortion coefficients [k1, k2, p1, p2, k3]
        dist_coeffs = np.array([k1, 0, 0, 0, 0], dtype=np.float32)
        
        # Apply distortion
        if k1 > 0:  # Wide FOV - barrel distortion
            distorted = cv2.undistort(img_cv, camera_matrix, -dist_coeffs)
        else:  # Narrow FOV - pincushion distortion
            distorted = cv2.undistort(img_cv, camera_matrix, dist_coeffs)
        
        # Convert back to PIL
        result = Image.fromarray(cv2.cvtColor(distorted, cv2.COLOR_BGR2RGB))
        
        return result
    
    def _reduce_acuity(self, image: Image.Image, acuity_factor: float) -> Image.Image:
        """
        Reduce image sharpness to simulate lower visual acuity.
        
        Args:
            acuity_factor: 1.0 = no change, <1.0 = blur
        """
        if acuity_factor >= 0.9:
            return image
        
        # Calculate blur radius inversely proportional to acuity
        blur_radius = (1.0 - acuity_factor) * 5.0
        
        # Apply Gaussian blur
        result = image.filter(ImageFilter.GaussianBlur(radius=blur_radius))
        
        return result
    
    def apply_localized_correction(self, image: Image.Image, 
                                   regions: list[Tuple[Tuple[int, int, int, int], 
                                                      Tuple[float, float, float]]]) -> Image.Image:
        """
        Apply localized color corrections to specific regions.
        
        Args:
            image: Input image
            regions: List of (bbox, (r_mult, g_mult, b_mult))
                    bbox = (x1, y1, x2, y2)
        
        Returns:
            Image with localized corrections
        """
        img_array = np.array(image, dtype=np.float32) / 255.0
        
        for bbox, (r, g, b) in regions:
            x1, y1, x2, y2 = bbox
            region = img_array[y1:y2, x1:x2]
            
            # Apply multipliers
            region[:, :, 0] *= r
            region[:, :, 1] *= g
            region[:, :, 2] *= b
            
            img_array[y1:y2, x1:x2] = np.clip(region, 0, 1)
        
        result = Image.fromarray((img_array * 255).astype(np.uint8))
        return result
    
    def apply_vector_distortion(self, image: Image.Image,
                               control_points: list[Tuple[Tuple[int, int], 
                                                         Tuple[int, int]]]) -> Image.Image:
        """
        Apply point-based vector distortion (image warping).
        
        Args:
            image: Input image
            control_points: List of ((src_x, src_y), (dst_x, dst_y))
        
        Returns:
            Warped image
        """
        if len(control_points) < 3:
            return image  # Need at least 3 points
        
        # Convert to OpenCV
        img_cv = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        h, w = img_cv.shape[:2]
        
        # Prepare point arrays
        src_points = np.float32([pt[0] for pt in control_points])
        dst_points = np.float32([pt[1] for pt in control_points])
        
        # Calculate affine transform (using first 3 points)
        if len(control_points) == 3:
            matrix = cv2.getAffineTransform(src_points[:3], dst_points[:3])
            warped = cv2.warpAffine(img_cv, matrix, (w, h))
        else:
            # Use perspective transform for 4+ points
            matrix = cv2.getPerspectiveTransform(src_points[:4], dst_points[:4])
            warped = cv2.warpPerspective(img_cv, matrix, (w, h))
        
        # Convert back to PIL
        result = Image.fromarray(cv2.cvtColor(warped, cv2.COLOR_BGR2RGB))
        
        return result
