"""
Minecraft Skin UV Layout Specification.

A Minecraft Java skin is a 64×64 RGBA PNG with specific UV regions.
This module defines the exact pixel coordinates for each body part.

UV Layout (64×64 texture):
┌─────────────────────────────────────────────────────────────┐
│ 0,0                                                      63,0│
│                                                              │
│  HEAD (8×8)          HAT (8×8)                             │
│  ┌────────┐          ┌────────┐                            │
│  │ 8,8    │          │40,8    │                            │
│  │        │          │        │                            │
│  │ 15,15  │          │47,15   │                            │
│  └────────┘          └────────┘                            │
│                                                              │
│  RIGHT ARM (4×12)     LEFT ARM (4×12)                       │
│  ┌────┐              ┌────┐                                 │
│  │44,20│             │36,52│                                │
│  │    │              │    │                                 │
│  │47,31│             │39,63│                                │
│  └────┘              └────┘                                 │
│                                                              │
│  BODY (8×12)         BODY OVERLAY (8×12)                    │
│  ┌────────┐          ┌────────┐                            │
│  │20,20   │          │20,36   │                            │
│  │        │          │        │                            │
│  │27,31   │          │27,47   │                            │
│  └────────┘          └────────┘                            │
│                                                              │
│  RIGHT LEG (4×12)     LEFT LEG (4×12)                       │
│  ┌────┐              ┌────┐                                 │
│  │4,20  │             │20,52│                                │
│  │     │              │    │                                 │
│  │7,31  │             │23,63│                                │
│  └────┘              └────┘                                 │
│                                                              │
│ 0,63                                                     63,63│
└─────────────────────────────────────────────────────────────┘

Steve model: Arms are 4 pixels wide
Alex model: Arms are 3 pixels wide (slim arms)
"""

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Tuple


class SkinModel(Enum):
    """Minecraft skin model type."""
    STEVE = "steve"
    ALEX = "alex"


@dataclass
class UVRegion:
    """Defines a rectangular region in the UV texture."""
    name: str
    x: int
    y: int
    width: int
    height: int
    requires_opaque: bool = True
    """If True, all pixels in this region must have alpha=255."""
    is_overlay: bool = False
    """If True, this is an overlay layer (can have transparency)."""


class SkinUVMap:
    """Minecraft skin UV coordinate mapping."""
    
    # Base layer regions (must be opaque)
    HEAD_FRONT = UVRegion("head_front", 8, 8, 8, 8, requires_opaque=True)
    HEAD_BACK = UVRegion("head_back", 24, 8, 8, 8, requires_opaque=True)
    HEAD_TOP = UVRegion("head_top", 8, 0, 8, 8, requires_opaque=True)
    HEAD_BOTTOM = UVRegion("head_bottom", 16, 0, 8, 8, requires_opaque=True)
    HEAD_LEFT = UVRegion("head_left", 0, 8, 8, 8, requires_opaque=True)
    HEAD_RIGHT = UVRegion("head_right", 16, 8, 8, 8, requires_opaque=True)
    
    BODY_FRONT = UVRegion("body_front", 20, 20, 8, 12, requires_opaque=True)
    BODY_BACK = UVRegion("body_back", 32, 20, 8, 12, requires_opaque=True)
    BODY_TOP = UVRegion("body_top", 20, 16, 8, 4, requires_opaque=True)
    BODY_BOTTOM = UVRegion("body_bottom", 28, 16, 8, 4, requires_opaque=True)
    BODY_LEFT = UVRegion("body_left", 16, 20, 4, 12, requires_opaque=True)
    BODY_RIGHT = UVRegion("body_right", 28, 20, 4, 12, requires_opaque=True)
    
    # Arms: Steve (4px wide) vs Alex (3px wide)
    RIGHT_ARM_FRONT_STEVE = UVRegion("right_arm_front_steve", 44, 20, 4, 12, requires_opaque=True)
    RIGHT_ARM_BACK_STEVE = UVRegion("right_arm_back_steve", 52, 20, 4, 12, requires_opaque=True)
    RIGHT_ARM_TOP_STEVE = UVRegion("right_arm_top_steve", 44, 16, 4, 4, requires_opaque=True)
    RIGHT_ARM_BOTTOM_STEVE = UVRegion("right_arm_bottom_steve", 48, 16, 4, 4, requires_opaque=True)
    RIGHT_ARM_LEFT_STEVE = UVRegion("right_arm_left_steve", 40, 20, 4, 12, requires_opaque=True)
    RIGHT_ARM_RIGHT_STEVE = UVRegion("right_arm_right_steve", 48, 20, 4, 12, requires_opaque=True)
    
    RIGHT_ARM_FRONT_ALEX = UVRegion("right_arm_front_alex", 44, 20, 3, 12, requires_opaque=True)
    RIGHT_ARM_BACK_ALEX = UVRegion("right_arm_back_alex", 53, 20, 3, 12, requires_opaque=True)
    RIGHT_ARM_TOP_ALEX = UVRegion("right_arm_top_alex", 44, 16, 3, 4, requires_opaque=True)
    RIGHT_ARM_BOTTOM_ALEX = UVRegion("right_arm_bottom_alex", 47, 16, 3, 4, requires_opaque=True)
    RIGHT_ARM_LEFT_ALEX = UVRegion("right_arm_left_alex", 40, 20, 3, 12, requires_opaque=True)
    RIGHT_ARM_RIGHT_ALEX = UVRegion("right_arm_right_alex", 47, 20, 3, 12, requires_opaque=True)
    
    LEFT_ARM_FRONT_STEVE = UVRegion("left_arm_front_steve", 36, 52, 4, 12, requires_opaque=True)
    LEFT_ARM_BACK_STEVE = UVRegion("left_arm_back_steve", 44, 52, 4, 12, requires_opaque=True)
    LEFT_ARM_TOP_STEVE = UVRegion("left_arm_top_steve", 36, 48, 4, 4, requires_opaque=True)
    LEFT_ARM_BOTTOM_STEVE = UVRegion("left_arm_bottom_steve", 40, 48, 4, 4, requires_opaque=True)
    LEFT_ARM_LEFT_STEVE = UVRegion("left_arm_left_steve", 32, 52, 4, 12, requires_opaque=True)
    LEFT_ARM_RIGHT_STEVE = UVRegion("left_arm_right_steve", 40, 52, 4, 12, requires_opaque=True)
    
    LEFT_ARM_FRONT_ALEX = UVRegion("left_arm_front_alex", 36, 52, 3, 12, requires_opaque=True)
    LEFT_ARM_BACK_ALEX = UVRegion("left_arm_back_alex", 45, 52, 3, 12, requires_opaque=True)
    LEFT_ARM_TOP_ALEX = UVRegion("left_arm_top_alex", 36, 48, 3, 4, requires_opaque=True)
    LEFT_ARM_BOTTOM_ALEX = UVRegion("left_arm_bottom_alex", 39, 48, 3, 4, requires_opaque=True)
    LEFT_ARM_LEFT_ALEX = UVRegion("left_arm_left_alex", 32, 52, 3, 12, requires_opaque=True)
    LEFT_ARM_RIGHT_ALEX = UVRegion("left_arm_right_alex", 39, 52, 3, 12, requires_opaque=True)
    
    RIGHT_LEG_FRONT = UVRegion("right_leg_front", 4, 20, 4, 12, requires_opaque=True)
    RIGHT_LEG_BACK = UVRegion("right_leg_back", 12, 20, 4, 12, requires_opaque=True)
    RIGHT_LEG_TOP = UVRegion("right_leg_top", 4, 16, 4, 4, requires_opaque=True)
    RIGHT_LEG_BOTTOM = UVRegion("right_leg_bottom", 8, 16, 4, 4, requires_opaque=True)
    RIGHT_LEG_LEFT = UVRegion("right_leg_left", 0, 20, 4, 12, requires_opaque=True)
    RIGHT_LEG_RIGHT = UVRegion("right_leg_right", 8, 20, 4, 12, requires_opaque=True)
    
    LEFT_LEG_FRONT = UVRegion("left_leg_front", 20, 52, 4, 12, requires_opaque=True)
    LEFT_LEG_BACK = UVRegion("left_leg_back", 28, 52, 4, 12, requires_opaque=True)
    LEFT_LEG_TOP = UVRegion("left_leg_top", 20, 48, 4, 4, requires_opaque=True)
    LEFT_LEG_BOTTOM = UVRegion("left_leg_bottom", 24, 48, 4, 4, requires_opaque=True)
    LEFT_LEG_LEFT = UVRegion("left_leg_left", 16, 52, 4, 12, requires_opaque=True)
    LEFT_LEG_RIGHT = UVRegion("left_leg_right", 24, 52, 4, 12, requires_opaque=True)
    
    # Overlay regions (can have transparency)
    HAT_FRONT = UVRegion("hat_front", 40, 8, 8, 8, requires_opaque=False, is_overlay=True)
    HAT_BACK = UVRegion("hat_back", 56, 8, 8, 8, requires_opaque=False, is_overlay=True)
    HAT_TOP = UVRegion("hat_top", 40, 0, 8, 8, requires_opaque=False, is_overlay=True)
    HAT_BOTTOM = UVRegion("hat_bottom", 48, 0, 8, 8, requires_opaque=False, is_overlay=True)
    HAT_LEFT = UVRegion("hat_left", 32, 8, 8, 8, requires_opaque=False, is_overlay=True)
    HAT_RIGHT = UVRegion("hat_right", 48, 8, 8, 8, requires_opaque=False, is_overlay=True)
    
    BODY_OVERLAY_FRONT = UVRegion("body_overlay_front", 20, 36, 8, 12, requires_opaque=False, is_overlay=True)
    BODY_OVERLAY_BACK = UVRegion("body_overlay_back", 32, 36, 8, 12, requires_opaque=False, is_overlay=True)
    BODY_OVERLAY_TOP = UVRegion("body_overlay_top", 20, 32, 8, 4, requires_opaque=False, is_overlay=True)
    BODY_OVERLAY_BOTTOM = UVRegion("body_overlay_bottom", 28, 32, 8, 4, requires_opaque=False, is_overlay=True)
    BODY_OVERLAY_LEFT = UVRegion("body_overlay_left", 16, 36, 4, 12, requires_opaque=False, is_overlay=True)
    BODY_OVERLAY_RIGHT = UVRegion("body_overlay_right", 28, 36, 4, 12, requires_opaque=False, is_overlay=True)
    
    RIGHT_ARM_OVERLAY_FRONT_STEVE = UVRegion("right_arm_overlay_front_steve", 44, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_BACK_STEVE = UVRegion("right_arm_overlay_back_steve", 52, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_TOP_STEVE = UVRegion("right_arm_overlay_top_steve", 44, 32, 4, 4, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_BOTTOM_STEVE = UVRegion("right_arm_overlay_bottom_steve", 48, 32, 4, 4, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_LEFT_STEVE = UVRegion("right_arm_overlay_left_steve", 40, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_RIGHT_STEVE = UVRegion("right_arm_overlay_right_steve", 48, 36, 4, 12, requires_opaque=False, is_overlay=True)
    
    RIGHT_ARM_OVERLAY_FRONT_ALEX = UVRegion("right_arm_overlay_front_alex", 44, 36, 3, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_BACK_ALEX = UVRegion("right_arm_overlay_back_alex", 53, 36, 3, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_TOP_ALEX = UVRegion("right_arm_overlay_top_alex", 44, 32, 3, 4, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_BOTTOM_ALEX = UVRegion("right_arm_overlay_bottom_alex", 47, 32, 3, 4, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_LEFT_ALEX = UVRegion("right_arm_overlay_left_alex", 40, 36, 3, 12, requires_opaque=False, is_overlay=True)
    RIGHT_ARM_OVERLAY_RIGHT_ALEX = UVRegion("right_arm_overlay_right_alex", 47, 36, 3, 12, requires_opaque=False, is_overlay=True)
    
    LEFT_ARM_OVERLAY_FRONT_STEVE = UVRegion("left_arm_overlay_front_steve", 52, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_BACK_STEVE = UVRegion("left_arm_overlay_back_steve", 60, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_TOP_STEVE = UVRegion("left_arm_overlay_top_steve", 52, 48, 4, 4, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_BOTTOM_STEVE = UVRegion("left_arm_overlay_bottom_steve", 56, 48, 4, 4, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_LEFT_STEVE = UVRegion("left_arm_overlay_left_steve", 48, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_RIGHT_STEVE = UVRegion("left_arm_overlay_right_steve", 56, 52, 4, 12, requires_opaque=False, is_overlay=True)
    
    LEFT_ARM_OVERLAY_FRONT_ALEX = UVRegion("left_arm_overlay_front_alex", 52, 52, 3, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_BACK_ALEX = UVRegion("left_arm_overlay_back_alex", 61, 52, 3, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_TOP_ALEX = UVRegion("left_arm_overlay_top_alex", 52, 48, 3, 4, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_BOTTOM_ALEX = UVRegion("left_arm_overlay_bottom_alex", 55, 48, 3, 4, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_LEFT_ALEX = UVRegion("left_arm_overlay_left_alex", 48, 52, 3, 12, requires_opaque=False, is_overlay=True)
    LEFT_ARM_OVERLAY_RIGHT_ALEX = UVRegion("left_arm_overlay_right_alex", 55, 52, 3, 12, requires_opaque=False, is_overlay=True)
    
    RIGHT_LEG_OVERLAY_FRONT = UVRegion("right_leg_overlay_front", 4, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_LEG_OVERLAY_BACK = UVRegion("right_leg_overlay_back", 12, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_LEG_OVERLAY_TOP = UVRegion("right_leg_overlay_top", 4, 32, 4, 4, requires_opaque=False, is_overlay=True)
    RIGHT_LEG_OVERLAY_BOTTOM = UVRegion("right_leg_overlay_bottom", 8, 32, 4, 4, requires_opaque=False, is_overlay=True)
    RIGHT_LEG_OVERLAY_LEFT = UVRegion("right_leg_overlay_left", 0, 36, 4, 12, requires_opaque=False, is_overlay=True)
    RIGHT_LEG_OVERLAY_RIGHT = UVRegion("right_leg_overlay_right", 8, 36, 4, 12, requires_opaque=False, is_overlay=True)
    
    LEFT_LEG_OVERLAY_FRONT = UVRegion("left_leg_overlay_front", 20, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_LEG_OVERLAY_BACK = UVRegion("left_leg_overlay_back", 28, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_LEG_OVERLAY_TOP = UVRegion("left_leg_overlay_top", 20, 48, 4, 4, requires_opaque=False, is_overlay=True)
    LEFT_LEG_OVERLAY_BOTTOM = UVRegion("left_leg_overlay_bottom", 24, 48, 4, 4, requires_opaque=False, is_overlay=True)
    LEFT_LEG_OVERLAY_LEFT = UVRegion("left_leg_overlay_left", 16, 52, 4, 12, requires_opaque=False, is_overlay=True)
    LEFT_LEG_OVERLAY_RIGHT = UVRegion("left_leg_overlay_right", 24, 52, 4, 12, requires_opaque=False, is_overlay=True)
    
    @classmethod
    def get_base_regions(cls, model: SkinModel) -> List[UVRegion]:
        """Get all base layer regions for the specified model."""
        regions = [
            cls.HEAD_FRONT, cls.HEAD_BACK, cls.HEAD_TOP, cls.HEAD_BOTTOM,
            cls.HEAD_LEFT, cls.HEAD_RIGHT,
            cls.BODY_FRONT, cls.BODY_BACK, cls.BODY_TOP, cls.BODY_BOTTOM,
            cls.BODY_LEFT, cls.BODY_RIGHT,
            cls.RIGHT_LEG_FRONT, cls.RIGHT_LEG_BACK, cls.RIGHT_LEG_TOP,
            cls.RIGHT_LEG_BOTTOM, cls.RIGHT_LEG_LEFT, cls.RIGHT_LEG_RIGHT,
            cls.LEFT_LEG_FRONT, cls.LEFT_LEG_BACK, cls.LEFT_LEG_TOP,
            cls.LEFT_LEG_BOTTOM, cls.LEFT_LEG_LEFT, cls.LEFT_LEG_RIGHT,
        ]
        
        if model == SkinModel.STEVE:
            regions.extend([
                cls.RIGHT_ARM_FRONT_STEVE, cls.RIGHT_ARM_BACK_STEVE,
                cls.RIGHT_ARM_TOP_STEVE, cls.RIGHT_ARM_BOTTOM_STEVE,
                cls.RIGHT_ARM_LEFT_STEVE, cls.RIGHT_ARM_RIGHT_STEVE,
                cls.LEFT_ARM_FRONT_STEVE, cls.LEFT_ARM_BACK_STEVE,
                cls.LEFT_ARM_TOP_STEVE, cls.LEFT_ARM_BOTTOM_STEVE,
                cls.LEFT_ARM_LEFT_STEVE, cls.LEFT_ARM_RIGHT_STEVE,
            ])
        else:  # ALEX
            regions.extend([
                cls.RIGHT_ARM_FRONT_ALEX, cls.RIGHT_ARM_BACK_ALEX,
                cls.RIGHT_ARM_TOP_ALEX, cls.RIGHT_ARM_BOTTOM_ALEX,
                cls.RIGHT_ARM_LEFT_ALEX, cls.RIGHT_ARM_RIGHT_ALEX,
                cls.LEFT_ARM_FRONT_ALEX, cls.LEFT_ARM_BACK_ALEX,
                cls.LEFT_ARM_TOP_ALEX, cls.LEFT_ARM_BOTTOM_ALEX,
                cls.LEFT_ARM_LEFT_ALEX, cls.LEFT_ARM_RIGHT_ALEX,
            ])
        
        return regions
    
    @classmethod
    def get_overlay_regions(cls, model: SkinModel) -> List[UVRegion]:
        """Get all overlay regions for the specified model."""
        regions = [
            cls.HAT_FRONT, cls.HAT_BACK, cls.HAT_TOP, cls.HAT_BOTTOM,
            cls.HAT_LEFT, cls.HAT_RIGHT,
            cls.BODY_OVERLAY_FRONT, cls.BODY_OVERLAY_BACK, cls.BODY_OVERLAY_TOP,
            cls.BODY_OVERLAY_BOTTOM, cls.BODY_OVERLAY_LEFT, cls.BODY_OVERLAY_RIGHT,
            cls.RIGHT_LEG_OVERLAY_FRONT, cls.RIGHT_LEG_OVERLAY_BACK,
            cls.RIGHT_LEG_OVERLAY_TOP, cls.RIGHT_LEG_OVERLAY_BOTTOM,
            cls.RIGHT_LEG_OVERLAY_LEFT, cls.RIGHT_LEG_OVERLAY_RIGHT,
            cls.LEFT_LEG_OVERLAY_FRONT, cls.LEFT_LEG_OVERLAY_BACK,
            cls.LEFT_LEG_OVERLAY_TOP, cls.LEFT_LEG_OVERLAY_BOTTOM,
            cls.LEFT_LEG_OVERLAY_LEFT, cls.LEFT_LEG_OVERLAY_RIGHT,
        ]
        
        if model == SkinModel.STEVE:
            regions.extend([
                cls.RIGHT_ARM_OVERLAY_FRONT_STEVE, cls.RIGHT_ARM_OVERLAY_BACK_STEVE,
                cls.RIGHT_ARM_OVERLAY_TOP_STEVE, cls.RIGHT_ARM_OVERLAY_BOTTOM_STEVE,
                cls.RIGHT_ARM_OVERLAY_LEFT_STEVE, cls.RIGHT_ARM_OVERLAY_RIGHT_STEVE,
                cls.LEFT_ARM_OVERLAY_FRONT_STEVE, cls.LEFT_ARM_OVERLAY_BACK_STEVE,
                cls.LEFT_ARM_OVERLAY_TOP_STEVE, cls.LEFT_ARM_OVERLAY_BOTTOM_STEVE,
                cls.LEFT_ARM_OVERLAY_LEFT_STEVE, cls.LEFT_ARM_OVERLAY_RIGHT_STEVE,
            ])
        else:  # ALEX
            regions.extend([
                cls.RIGHT_ARM_OVERLAY_FRONT_ALEX, cls.RIGHT_ARM_OVERLAY_BACK_ALEX,
                cls.RIGHT_ARM_OVERLAY_TOP_ALEX, cls.RIGHT_ARM_OVERLAY_BOTTOM_ALEX,
                cls.RIGHT_ARM_OVERLAY_LEFT_ALEX, cls.RIGHT_ARM_OVERLAY_RIGHT_ALEX,
                cls.LEFT_ARM_OVERLAY_FRONT_ALEX, cls.LEFT_ARM_OVERLAY_BACK_ALEX,
                cls.LEFT_ARM_OVERLAY_TOP_ALEX, cls.LEFT_ARM_OVERLAY_BOTTOM_ALEX,
                cls.LEFT_ARM_OVERLAY_LEFT_ALEX, cls.LEFT_ARM_OVERLAY_RIGHT_ALEX,
            ])
        
        return regions
    
    @classmethod
    def get_all_regions(cls, model: SkinModel) -> List[UVRegion]:
        """Get all regions (base + overlay) for the specified model."""
        return cls.get_base_regions(model) + cls.get_overlay_regions(model)
    
    @classmethod
    def get_region_mask(cls, region: UVRegion) -> List[Tuple[int, int]]:
        """Get all pixel coordinates (x, y) within a region."""
        coords = []
        for y in range(region.y, region.y + region.height):
            for x in range(region.x, region.x + region.width):
                if 0 <= x < 64 and 0 <= y < 64:
                    coords.append((x, y))
        return coords
