"""Tests for skin_spec module."""

import pytest
from skin_gen.skin_spec import SkinModel, SkinUVMap, UVRegion


def test_steve_base_regions():
    """Test that Steve model has correct base regions."""
    regions = SkinUVMap.get_base_regions(SkinModel.STEVE)
    assert len(regions) > 0
    
    # Check that all arm regions are 4px wide for Steve
    arm_regions = [r for r in regions if "arm" in r.name and "steve" in r.name]
    for region in arm_regions:
        if "front" in region.name or "back" in region.name:
            assert region.width == 4, f"{region.name} should be 4px wide for Steve"


def test_alex_base_regions():
    """Test that Alex model has correct base regions."""
    regions = SkinUVMap.get_base_regions(SkinModel.ALEX)
    assert len(regions) > 0
    
    # Check that all arm regions are 3px wide for Alex
    arm_regions = [r for r in regions if "arm" in r.name and "alex" in r.name]
    for region in arm_regions:
        if "front" in region.name or "back" in region.name:
            assert region.width == 3, f"{region.name} should be 3px wide for Alex"


def test_region_coordinates():
    """Test that all regions are within 64×64 bounds."""
    for model in [SkinModel.STEVE, SkinModel.ALEX]:
        regions = SkinUVMap.get_all_regions(model)
        for region in regions:
            assert 0 <= region.x < 64, f"{region.name}: x={region.x} out of bounds"
            assert 0 <= region.y < 64, f"{region.name}: y={region.y} out of bounds"
            assert region.x + region.width <= 64, f"{region.name}: width extends beyond 64"
            assert region.y + region.height <= 64, f"{region.name}: height extends beyond 64"


def test_region_mask():
    """Test that region masks return valid coordinates."""
    region = SkinUVMap.HEAD_FRONT
    coords = SkinUVMap.get_region_mask(region)
    
    assert len(coords) == 64  # 8×8 = 64 pixels
    assert (8, 8) in coords
    assert (15, 15) in coords
    assert (7, 7) not in coords  # Before region
    assert (16, 16) not in coords  # After region
    
    # All coords should be within bounds
    for x, y in coords:
        assert 0 <= x < 64
        assert 0 <= y < 64


def test_base_regions_require_opaque():
    """Test that all base regions require opacity."""
    for model in [SkinModel.STEVE, SkinModel.ALEX]:
        regions = SkinUVMap.get_base_regions(model)
        for region in regions:
            assert region.requires_opaque, f"{region.name} should require opacity"
            assert not region.is_overlay, f"{region.name} should not be overlay"


def test_overlay_regions():
    """Test that overlay regions allow transparency."""
    for model in [SkinModel.STEVE, SkinModel.ALEX]:
        regions = SkinUVMap.get_overlay_regions(model)
        for region in regions:
            assert region.is_overlay, f"{region.name} should be overlay"
            # Overlays don't require opacity
            assert not region.requires_opaque, f"{region.name} should allow transparency"
