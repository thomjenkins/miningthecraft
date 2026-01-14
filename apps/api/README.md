# Skin Generator API

FastAPI service for generating Minecraft skins.

## Setup

1. Install dependencies:
```bash
pip install -e .
```

2. Run the API server:
```bash
python -m skin_gen.api
# or
uvicorn skin_gen.api:app --reload
```

3. Test the CLI:
```bash
python -m skin_gen.generate --prompt "a red robot" --n 4 --outdir outputs/
```

## Environment Variables

- `CUDA_VISIBLE_DEVICES`: Control which GPU to use
- `HF_HOME`: HuggingFace cache directory

## API Endpoints

- `POST /api/generate`: Create a generation job
- `GET /api/jobs/{job_id}`: Get job status
- `GET /api/jobs/{job_id}/skin`: Download generated skin
