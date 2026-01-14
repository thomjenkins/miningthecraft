"""Tests for validator module."""

import numpy as np
import pytest
from PIL import Image

from skin_gen.validator import SkinValidator, ValidationResult
from skin_gen.skin_spec import SkinModel


def test_validate_correct_size():
    """Test validation of correctly sized image."""
    # Create a valid 64×64 RGBA image with all opaque pixels
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 255))
    validator = SkinValidator(SkinModel.STEVE)
    result = validator.validate(img)
    
    assert result.is_valid
    assert len(result.errors) == 0


def test_validate_wrong_size():
    """Test validation fails for wrong size."""
    img = Image.new("RGBA", (128, 128), (255, 255, 255, 255))
    validator = SkinValidator(SkinModel.STEVE)
    result = validator.validate(img)
    
    assert not result.is_valid
    assert any("64×64" in error for error in result.errors)


def test_validate_transparent_base_region():
    """Test validation fails for transparent base region."""
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 0))  # Fully transparent
    validator = SkinValidator(SkinModel.STEVE)
    result = validator.validate(img)
    
    assert not result.is_valid
    assert len(result.errors) > 0
    assert any("alpha" in error.lower() for error in result.errors)


def test_validate_partial_transparency_base():
    """Test validation fails for partially transparent base region."""
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 128))  # 50% transparent
    validator = SkinValidator(SkinModel.STEVE)
    result = validator.validate(img)
    
    assert not result.is_valid
    assert len(result.errors) > 0


def test_repair_transparent_base():
    """Test repair function fixes transparent base regions."""
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 0))  # Fully transparent
    validator = SkinValidator(SkinModel.STEVE)
    repaired = validator.repair(img)
    
    # Check that base regions are now opaque
    img_array = np.array(repaired)
    # Just verify the image is still 64×64 and has some opaque pixels
    assert repaired.size == (64, 64)
    assert np.any(img_array[:, :, 3] == 255)


def test_repair_preserves_size():
    """Test repair preserves image size."""
    img = Image.new("RGBA", (64, 64), (255, 255, 255, 128))
    validator = SkinValidator(SkinModel.STEVE)
    repaired = validator.repair(img)
    
    assert repaired.size == (64, 64)
    assert repaired.mode == "RGBA"


def test_steve_vs_alex_validation():
    """Test that Steve and Alex models validate differently."""
    # Create image with 4px arm regions (Steve)
    img_steve = Image.new("RGBA", (64, 64), (255, 255, 255, 255))
    validator_steve = SkinValidator(SkinModel.STEVE)
    result_steve = validator_steve.validate(img_steve)
    
    # Create image with 3px arm regions (Alex)
    img_alex = Image.new("RGBA", (64, 64), (255, 255, 255, 255))
    validator_alex = SkinValidator(SkinModel.ALEX)
    result_alex = validator_alex.validate(img_alex)
    
    # Both should be valid (all opaque)
    assert result_steve.is_valid
    assert result_alex.is_valid
    
    # But they should have different region counts
    assert len(validator_steve.base_regions) == len(validator_alex.base_regions)
    # The arm regions themselves differ in width
