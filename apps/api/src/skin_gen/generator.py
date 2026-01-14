"""
Minecraft Skin Generator.

Uses Stable Diffusion XL to generate skin textures from text prompts.
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any
import torch
from PIL import Image
import numpy as np
from diffusers import StableDiffusionXLPipeline
from accelerate import Accelerator

from .skin_spec import SkinModel
from .validator import SkinValidator, ValidationResult


class SkinGenerator:
    """Generates Minecraft skins using SDXL."""
    
    def __init__(
        self,
        model_id: str = "stabilityai/stable-diffusion-xl-base-1.0",
        device: Optional[str] = None,
        use_cpu: bool = False,
    ):
        """
        Initialize the generator.
        
        Args:
            model_id: HuggingFace model ID for SDXL
            device: Torch device (auto-detected if None)
            use_cpu: Force CPU usage even if GPU available
        """
        self.model_id = model_id
        self.device = device or self._detect_device(use_cpu)
        self.pipeline: Optional[StableDiffusionXLPipeline] = None
        self._load_pipeline()
    
    def _detect_device(self, force_cpu: bool) -> str:
        """Detect and return appropriate device."""
        if force_cpu:
            return "cpu"
        
        if torch.cuda.is_available():
            return "cuda"
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"  # Apple Silicon
        else:
            print("Warning: No GPU detected, using CPU (will be slow)")
            return "cpu"
    
    def _load_pipeline(self):
        """Load the SDXL pipeline."""
        print(f"Loading SDXL model: {self.model_id} on {self.device}...")
        try:
            self.pipeline = StableDiffusionXLPipeline.from_pretrained(
                self.model_id,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                variant="fp16" if self.device == "cuda" else None,
            )
            self.pipeline = self.pipeline.to(self.device)
            
            # Enable memory efficient attention if available
            if hasattr(self.pipeline, "enable_attention_slicing"):
                self.pipeline.enable_attention_slicing()
            
            print("Model loaded successfully")
        except Exception as e:
            raise RuntimeError(f"Failed to load model: {e}")
    
    def _build_prompt(self, user_prompt: str) -> str:
        """
        Build optimized prompt for Minecraft skin generation.
        
        Args:
            user_prompt: User's text description
        
        Returns:
            Enhanced prompt with skin-specific guidance
        """
        # Base prompt template
        base_template = (
            "minecraft skin texture, 64x64 pixel art, flat UV atlas layout, "
            "crisp edges, no gradients, no text, no watermark, "
            "top-down view of texture map, pixelated, blocky style"
        )
        
        # Combine user prompt with template
        full_prompt = f"{user_prompt}, {base_template}"
        
        return full_prompt
    
    def _build_negative_prompt(self) -> str:
        """Build negative prompt to suppress unwanted features."""
        return (
            "3D render, perspective, depth, blur, gradient, smooth shading, "
            "text, watermark, logo, signature, realistic, photorealistic, "
            "rounded edges, anti-aliased, smooth curves"
        )
    
    def generate_candidate(
        self,
        prompt: str,
        num_inference_steps: int = 30,
        guidance_scale: float = 7.5,
        seed: Optional[int] = None,
    ) -> Image.Image:
        """
        Generate a single candidate image.
        
        Args:
            prompt: Text prompt
            num_inference_steps: Number of diffusion steps
            guidance_scale: Classifier-free guidance scale
            seed: Random seed for reproducibility
        
        Returns:
            PIL Image (512×512 or 1024×1024, depending on model)
        """
        if self.pipeline is None:
            raise RuntimeError("Pipeline not loaded")
        
        enhanced_prompt = self._build_prompt(prompt)
        negative_prompt = self._build_negative_prompt()
        
        generator = None
        if seed is not None:
            generator = torch.Generator(device=self.device).manual_seed(seed)
        
        result = self.pipeline(
            prompt=enhanced_prompt,
            negative_prompt=negative_prompt,
            num_inference_steps=num_inference_steps,
            guidance_scale=guidance_scale,
            generator=generator,
            width=1024,  # SDXL default
            height=1024,
        )
        
        return result.images[0]
    
    def downsample_to_skin(self, image: Image.Image) -> Image.Image:
        """
        Downsample image to 64×64 using nearest-neighbor interpolation.
        
        Args:
            image: Input image (any size)
        
        Returns:
            64×64 RGBA image
        """
        if image.mode != "RGBA":
            image = image.convert("RGBA")
        
        # Use nearest-neighbor to preserve pixel art style
        return image.resize((64, 64), Image.Resampling.NEAREST)
    
    def generate_validated_skin(
        self,
        prompt: str,
        model: SkinModel = SkinModel.STEVE,
        num_candidates: int = 8,
        num_inference_steps: int = 30,
        guidance_scale: float = 7.5,
        max_attempts: Optional[int] = None,
    ) -> tuple[Optional[Image.Image], Dict[str, Any]]:
        """
        Generate multiple candidates and return the first valid skin.
        
        Args:
            prompt: Text prompt
            model: Steve or Alex model
            num_candidates: Number of candidates to generate
            num_inference_steps: Diffusion steps per candidate
            guidance_scale: Guidance scale
            max_attempts: Max attempts (None = use num_candidates)
        
        Returns:
            Tuple of (validated_skin_image, metadata_dict)
            If no valid skin found, returns (None, metadata)
        """
        if max_attempts is None:
            max_attempts = num_candidates
        
        validator = SkinValidator(model)
        metadata = {
            "prompt": prompt,
            "model": model.value,
            "num_candidates": num_candidates,
            "attempts": 0,
            "valid_count": 0,
            "errors": [],
        }
        
        for attempt in range(max_attempts):
            metadata["attempts"] = attempt + 1
            
            try:
                # Generate candidate
                seed = None if attempt == 0 else attempt * 1000  # Vary seeds
                candidate = self.generate_candidate(
                    prompt,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    seed=seed,
                )
                
                # Downsample to 64×64
                skin_image = self.downsample_to_skin(candidate)
                
                # Validate
                result = validator.validate(skin_image)
                
                if result.is_valid:
                    metadata["valid_count"] += 1
                    metadata["status"] = "success"
                    metadata["attempts_until_valid"] = attempt + 1
                    return skin_image, metadata
                else:
                    # Try to repair
                    repaired = validator.repair(skin_image)
                    repair_result = validator.validate(repaired)
                    
                    if repair_result.is_valid:
                        metadata["valid_count"] += 1
                        metadata["status"] = "success_after_repair"
                        metadata["attempts_until_valid"] = attempt + 1
                        return repaired, metadata
                    else:
                        metadata["errors"].append({
                            "attempt": attempt + 1,
                            "errors": result.errors[:3],  # First 3 errors
                        })
            
            except Exception as e:
                metadata["errors"].append({
                    "attempt": attempt + 1,
                    "exception": str(e),
                })
        
        metadata["status"] = "failed"
        return None, metadata
    
    def save_skin(
        self,
        skin_image: Image.Image,
        output_dir: Path,
        filename: str = "skin.png",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> tuple[Path, Path]:
        """
        Save skin image and metadata.
        
        Args:
            skin_image: 64×64 skin image
            output_dir: Output directory
            filename: Output filename
            metadata: Optional metadata dict
        
        Returns:
            Tuple of (image_path, metadata_path)
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        image_path = output_dir / filename
        skin_image.save(image_path, "PNG")
        
        metadata_path = output_dir / filename.replace(".png", "_metadata.json")
        if metadata:
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)
        
        return image_path, metadata_path
