"""CLI entry point for skin generation."""

import argparse
import sys
from pathlib import Path

from .generator import SkinGenerator
from .skin_spec import SkinModel


def main():
    """CLI main function."""
    parser = argparse.ArgumentParser(
        description="Generate Minecraft skins from text prompts"
    )
    parser.add_argument(
        "--prompt",
        type=str,
        required=True,
        help="Text prompt describing the skin",
    )
    parser.add_argument(
        "--n",
        type=int,
        default=8,
        help="Number of candidates to generate (default: 8)",
    )
    parser.add_argument(
        "--model",
        type=str,
        choices=["steve", "alex"],
        default="steve",
        help="Skin model type (default: steve)",
    )
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path("outputs"),
        help="Output directory (default: outputs)",
    )
    parser.add_argument(
        "--model-id",
        type=str,
        default="stabilityai/stable-diffusion-xl-base-1.0",
        help="HuggingFace model ID (default: stabilityai/stable-diffusion-xl-base-1.0)",
    )
    parser.add_argument(
        "--cpu",
        action="store_true",
        help="Force CPU usage (even if GPU available)",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=30,
        help="Number of inference steps (default: 30)",
    )
    parser.add_argument(
        "--guidance",
        type=float,
        default=7.5,
        help="Guidance scale (default: 7.5)",
    )
    
    args = parser.parse_args()
    
    # Convert model string to enum
    model = SkinModel.STEVE if args.model == "steve" else SkinModel.ALEX
    
    print(f"Generating skin with prompt: '{args.prompt}'")
    print(f"Model: {args.model}, Candidates: {args.n}")
    print(f"Output directory: {args.outdir}")
    print()
    
    try:
        # Initialize generator
        generator = SkinGenerator(
            model_id=args.model_id,
            use_cpu=args.cpu,
        )
        
        # Generate validated skin
        skin_image, metadata = generator.generate_validated_skin(
            prompt=args.prompt,
            model=model,
            num_candidates=args.n,
            num_inference_steps=args.steps,
            guidance_scale=args.guidance,
        )
        
        if skin_image is None:
            print("❌ Failed to generate valid skin after all attempts")
            print(f"Errors: {metadata.get('errors', [])}")
            sys.exit(1)
        
        # Save results
        image_path, metadata_path = generator.save_skin(
            skin_image,
            args.outdir,
            filename="best.png",
            metadata=metadata,
        )
        
        print(f"✅ Success! Generated valid skin after {metadata['attempts_until_valid']} attempts")
        print(f"   Pass rate: {metadata['valid_count']}/{metadata['attempts']} candidates passed")
        print(f"   Saved to: {image_path}")
        print(f"   Metadata: {metadata_path}")
        
        # Print validation summary
        if metadata.get('status') == 'success_after_repair':
            print("   Note: Skin was repaired to pass validation")
        
    except KeyboardInterrupt:
        print("\n❌ Interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
