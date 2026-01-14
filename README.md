# Minecraft Skin Generator

A full-stack application for generating and customizing Minecraft Java skins from text prompts using Stable Diffusion XL.

## Features

- **Text-to-Skin Generation**: Generate Minecraft skins from natural language descriptions
- **SDXL-Powered**: Uses Stable Diffusion XL for high-quality texture generation
- **Automatic Validation**: Validates generated skins against Minecraft's UV layout specifications
- **Steve & Alex Support**: Supports both classic (Steve) and slim (Alex) arm models
- **Web Customizer**: Simple web interface with 2D editor and 3D preview (coming soon)
- **CLI Tool**: Command-line interface for batch generation

## Architecture

```
MiningTheCraft/
├── apps/
│   ├── api/          # FastAPI backend service
│   │   └── src/
│   │       └── skin_gen/
│   │           ├── skin_spec.py    # UV coordinate maps
│   │           ├── validator.py     # Skin validation logic
│   │           ├── generator.py     # SDXL generation pipeline
│   │           ├── api.py           # FastAPI endpoints
│   │           └── __main__.py      # CLI entry point
│   └── web/          # Next.js frontend
│       └── app/
│           ├── page.tsx              # Main page
│           └── components/
│               ├── SkinGenerator.tsx # Generation UI
│               └── SkinEditor.tsx    # Editor UI
└── outputs/          # Generated skins (gitignored)
```

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** and **pnpm 8+**
- **CUDA-capable GPU** (recommended, but CPU fallback available)
- **8GB+ RAM** (16GB+ recommended for SDXL)
- **~10GB disk space** for model weights

## Setup

### 1. Install Python Dependencies

```bash
cd apps/api
pip install -e .
```

**Note**: On first run, the SDXL model will be downloaded from HuggingFace (~6GB). This may take several minutes depending on your connection.

### 2. Install Node.js Dependencies

```bash
# From project root
pnpm install
```

### 3. Verify CUDA (Optional but Recommended)

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

If CUDA is not available, the system will fall back to CPU (much slower). For Apple Silicon Macs, MPS (Metal Performance Shaders) will be used automatically.

## Usage

### CLI Generation

Test the generation pipeline directly:

```bash
cd apps/api
python -m skin_gen.generate --prompt "a red robot with blue eyes" --n 8 --model steve --outdir ../../outputs/
```

Options:
- `--prompt`: Text description of the skin
- `--n`: Number of candidates to generate (default: 8)
- `--model`: `steve` or `alex` (default: steve)
- `--outdir`: Output directory (default: outputs/)
- `--model-id`: HuggingFace model ID (default: stabilityai/stable-diffusion-xl-base-1.0)
- `--cpu`: Force CPU usage
- `--steps`: Number of inference steps (default: 30)
- `--guidance`: Guidance scale (default: 7.5)

The CLI will:
1. Generate N candidate images at 1024×1024
2. Downsample each to 64×64 using nearest-neighbor
3. Validate each candidate
4. Return the first valid skin (or attempt repair)
5. Save `best.png` and `best_metadata.json` to the output directory

### Web Application

1. **Start the API server**:
```bash
cd apps/api
python -m skin_gen.api
# or
uvicorn skin_gen.api:app --reload --port 8000
```

2. **Start the Next.js frontend** (in a new terminal):
```bash
cd apps/web
pnpm dev
```

3. **Open your browser**:
   - Frontend: http://localhost:3000
   - API docs: http://localhost:8000/docs

### API Endpoints

- `POST /api/generate`: Create a generation job
  ```json
  {
    "prompt": "a red robot",
    "model": "steve",
    "num_candidates": 8
  }
  ```

- `GET /api/jobs/{job_id}`: Get job status
- `GET /api/jobs/{job_id}/skin`: Download generated skin PNG

## How It Works

### Skin Specification

Minecraft Java skins are 64×64 RGBA PNG files with a specific UV layout:
- **Base layer**: Head, body, arms, legs (must be fully opaque)
- **Overlay layer**: Optional details (can have transparency)
- **Steve model**: 4-pixel-wide arms
- **Alex model**: 3-pixel-wide arms (slim)

The `skin_spec.py` module defines exact pixel coordinates for each body part region.

### Generation Pipeline

1. **Prompt Enhancement**: User prompt is combined with skin-specific guidance:
   - "minecraft skin texture, 64x64 pixel art, flat UV atlas layout..."
   - Negative prompt suppresses 3D renders, gradients, text, watermarks

2. **SDXL Generation**: Generates at 1024×1024 resolution

3. **Downsampling**: Nearest-neighbor resize to 64×64 (preserves pixel art style)

4. **Validation**: Checks:
   - Image is exactly 64×64
   - Base layer regions are fully opaque (alpha=255)
   - Overlay regions can have transparency
   - No alpha in disallowed regions
   - Steve/Alex arm width matches chosen model

5. **Repair**: If validation fails, attempts automatic repair:
   - Clamps alpha to 0 or 255
   - Fills transparent base regions with default skin tone

6. **Retry Loop**: Generates multiple candidates until one passes validation

### Validation Rules

The validator enforces:
- ✅ Exact 64×64 dimensions
- ✅ Base layer opacity (head, body, limbs)
- ✅ Overlay transparency allowed
- ✅ Model-specific arm widths
- ✅ UV region boundaries

## Development

### Running Tests

```bash
cd apps/api
pytest tests/
```

### Project Structure

- `skin_spec.py`: UV coordinate maps and region definitions
- `validator.py`: Validation logic and repair functions
- `generator.py`: SDXL pipeline and generation orchestration
- `api.py`: FastAPI service with job queue
- `__main__.py`: CLI interface

### Future Enhancements

- [ ] 3D preview integration (skinview3d)
- [ ] Pixel-level editing in web UI
- [ ] Redis job queue for production
- [ ] Batch generation API
- [ ] Skin repair/optimization tools
- [ ] LoRA fine-tuning for better skin generation

## Troubleshooting

### CUDA Out of Memory

If you get CUDA OOM errors:
- Reduce `num_candidates` (try 4 instead of 8)
- Use `--cpu` flag for CPU fallback
- Reduce `--steps` (try 20 instead of 30)

### Slow Generation

- Ensure CUDA is available: `python -c "import torch; print(torch.cuda.is_available())"`
- First generation is slow (model loading), subsequent ones are faster
- CPU generation is 10-50x slower than GPU

### Model Download Issues

If HuggingFace download fails:
- Set `HF_HOME` environment variable
- Use `huggingface-cli login` if accessing private models
- Check disk space (need ~10GB free)

### Validation Always Fails

- Try increasing `num_candidates` (more attempts)
- Check that the model is generating pixel-art style images
- Review validation errors in metadata JSON

## License

This project uses permissively licensed libraries:
- SDXL: Apache 2.0
- FastAPI: MIT
- Next.js: MIT
- All dependencies are permissively licensed

## Credits

- Built with [Stable Diffusion XL](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0)
- Inspired by Minecraft skin generation research
- UV layout based on official Minecraft specifications
