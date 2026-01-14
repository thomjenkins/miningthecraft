# Quick Start Guide

## First Run

### 1. Install Python Dependencies

```bash
cd apps/api
pip install -r requirements.txt
# or
pip install -e .
```

**First-time setup**: The SDXL model (~6GB) will be downloaded automatically on first use. This may take 10-20 minutes depending on your connection.

### 2. Install Node.js Dependencies

```bash
# From project root
pnpm install
```

### 3. Test CLI Generation

```bash
cd apps/api
python -m skin_gen.generate --prompt "a red robot" --n 4 --outdir ../../outputs/
```

This will:
- Generate 4 candidate skins
- Validate each one
- Save the first valid skin to `outputs/best.png`
- Show pass rate and metadata

**Expected output:**
```
✅ Success! Generated valid skin after X attempts
   Pass rate: Y/Z candidates passed
   Saved to: outputs/best.png
   Metadata: outputs/best_metadata.json
```

### 4. Start the Web Application

**Terminal 1 - API Server:**
```bash
cd apps/api
python -m skin_gen.api
```

Wait for: `Application startup complete` and `Uvicorn running on http://0.0.0.0:8000`

**Terminal 2 - Web Frontend:**
```bash
cd apps/web
pnpm dev
```

Wait for: `Ready in X ms` and `Local: http://localhost:3000`

### 5. Open in Browser

- Frontend: http://localhost:3000
- API Docs: http://localhost:8000/docs

## Troubleshooting

### "CUDA out of memory"
- Use `--cpu` flag: `python -m skin_gen.generate --prompt "..." --cpu`
- Reduce candidates: `--n 2` instead of `--n 8`

### "Module not found"
- Make sure you're in the `apps/api` directory
- Run `pip install -e .` to install the package

### "Port already in use"
- Change API port: `uvicorn skin_gen.api:app --port 8001`
- Update `next.config.js` rewrite destination to match

### Slow Generation
- First generation is always slow (model loading)
- Check GPU: `python -c "import torch; print(torch.cuda.is_available())"`
- CPU is 10-50x slower than GPU

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check `outputs/best_metadata.json` to see validation details
- Experiment with different prompts and model settings
