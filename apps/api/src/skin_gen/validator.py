"""
Minecraft Skin Validator.

Validates that a 64×64 RGBA image conforms to Minecraft skin specifications.
"""

from dataclasses import dataclass
from typing import List, Tuple
import numpy as np
from PIL import Image

from .skin_spec import SkinModel, SkinUVMap, UVRegion


@dataclass
class ValidationResult:
    """Result of skin validation."""
    is_valid: bool
    errors: List[str]
    warnings: List[str]


class SkinValidator:
    """Validates Minecraft skins against specification."""
    
    def __init__(self, model: SkinModel = SkinModel.STEVE):
        self.model = model
        self.base_regions = SkinUVMap.get_base_regions(model)
        self.overlay_regions = SkinUVMap.get_overlay_regions(model)
    
    def validate(self, image: Image.Image) -> ValidationResult:
        """
        Validate a skin image.
        
        Args:
            image: PIL Image (should be 64×64 RGBA)
        
        Returns:
            ValidationResult with pass/fail and error list
        """
        errors: List[str] = []
        warnings: List[str] = []
        
        # Check dimensions
        if image.size != (64, 64):
            errors.append(f"Image size must be 64×64, got {image.size}")
            return ValidationResult(False, errors, warnings)
        
        # Ensure RGBA mode
        if image.mode != "RGBA":
            image = image.convert("RGBA")
        
        # Convert to numpy array for efficient pixel access
        img_array = np.array(image)
        
        # Validate base layer regions (must be opaque)
        for region in self.base_regions:
            if region.requires_opaque:
                region_errors = self._validate_region_opacity(
                    img_array, region, f"Base layer region '{region.name}'"
                )
                errors.extend(region_errors)
        
        # Validate overlay regions (can have transparency, but check bounds)
        for region in self.overlay_regions:
            # Overlay regions can be transparent, but pixels must be within bounds
            region_errors = self._validate_region_bounds(
                img_array, region, f"Overlay region '{region.name}'"
            )
            warnings.extend(region_errors)  # Warnings, not errors
        
        # Check for alpha in disallowed regions (outside defined regions)
        # For now, we allow transparency in undefined areas, but warn
        undefined_alpha_errors = self._check_undefined_alpha(img_array)
        warnings.extend(undefined_alpha_errors)
        
        is_valid = len(errors) == 0
        return ValidationResult(is_valid, errors, warnings)
    
    def _validate_region_opacity(
        self, img_array: np.ndarray, region: UVRegion, region_name: str
    ) -> List[str]:
        """Check that a region is fully opaque."""
        errors = []
        coords = SkinUVMap.get_region_mask(region)
        
        for x, y in coords:
            alpha = img_array[y, x, 3]
            if alpha < 255:
                errors.append(
                    f"{region_name}: pixel ({x}, {y}) has alpha={alpha}, must be 255"
                )
                # Only report first few errors per region to avoid spam
                if len(errors) >= 5:
                    errors.append(f"{region_name}: ... (more opaque violations)")
                    break
        
        return errors
    
    def _validate_region_bounds(
        self, img_array: np.ndarray, region: UVRegion, region_name: str
    ) -> List[str]:
        """Check that region coordinates are within image bounds."""
        warnings = []
        if region.x + region.width > 64 or region.y + region.height > 64:
            warnings.append(
                f"{region_name}: region extends beyond image bounds"
            )
        return warnings
    
    def _check_undefined_alpha(
        self, img_array: np.ndarray
    ) -> List[str]:
        """Check for transparency in undefined regions (warnings only)."""
        warnings = []
        all_regions = self.base_regions + self.overlay_regions
        
        # Create a mask of all defined regions
        defined_mask = np.zeros((64, 64), dtype=bool)
        for region in all_regions:
            coords = SkinUVMap.get_region_mask(region)
            for x, y in coords:
                defined_mask[y, x] = True
        
        # Check for transparency in undefined regions
        alpha_channel = img_array[:, :, 3]
        undefined_transparent = np.where(
            (~defined_mask) & (alpha_channel < 255)
        )
        
        if len(undefined_transparent[0]) > 0:
            count = len(undefined_transparent[0])
            warnings.append(
                f"Found {count} transparent pixels in undefined regions "
                "(allowed but may cause rendering issues)"
            )
        
        return warnings
    
    def repair(self, image: Image.Image) -> Image.Image:
        """
        Attempt to repair common validation issues.
        
        - Clamp alpha values to 0 or 255 (no partial transparency in base regions)
        - Fill base layer regions with opaque pixels if they're transparent
        
        Args:
            image: PIL Image (64×64 RGBA)
        
        Returns:
            Repaired PIL Image
        """
        if image.size != (64, 64):
            raise ValueError("Image must be 64×64")
        
        if image.mode != "RGBA":
            image = image.convert("RGBA")
        
        img_array = np.array(image).copy()
        
        # Repair base layer regions: ensure full opacity
        for region in self.base_regions:
            if region.requires_opaque:
                coords = SkinUVMap.get_region_mask(region)
                for x, y in coords:
                    # If alpha is not 255, set it to 255
                    if img_array[y, x, 3] < 255:
                        # If the pixel is fully transparent, fill with a default color
                        if img_array[y, x, 3] == 0:
                            # Use a default skin tone (light beige)
                            img_array[y, x] = [255, 219, 172, 255]
                        else:
                            # Just make it fully opaque
                            img_array[y, x, 3] = 255
        
        # Clamp all alpha values to 0 or 255 (quantize transparency)
        # This helps with validation but may lose some overlay detail
        alpha_channel = img_array[:, :, 3]
        img_array[:, :, 3] = np.where(alpha_channel > 127, 255, 0)
        
        return Image.fromarray(img_array, mode="RGBA")
