# Project Structure

```
MiningTheCraft/
├── README.md                    # Main documentation
├── QUICKSTART.md                # Quick start guide
├── package.json                 # Monorepo root package.json
├── pnpm-workspace.yaml          # pnpm workspace config
├── turbo.json                   # Turborepo config
├── .gitignore                   # Git ignore rules
│
├── apps/
│   ├── api/                     # FastAPI backend
│   │   ├── README.md
│   │   ├── pyproject.toml       # Python project config
│   │   ├── requirements.txt     # Python dependencies
│   │   ├── setup.py             # Package setup
│   │   ├── src/
│   │   │   ├── main.py          # API entry point
│   │   │   └── skin_gen/        # Main package
│   │   │       ├── __init__.py
│   │   │       ├── __main__.py  # CLI entry point
│   │   │       ├── skin_spec.py # UV coordinate maps
│   │   │       ├── validator.py # Validation logic
│   │   │       ├── generator.py # SDXL pipeline
│   │   │       └── api.py       # FastAPI endpoints
│   │   └── tests/               # Unit tests
│   │       ├── __init__.py
│   │       ├── test_skin_spec.py
│   │       └── test_validator.py
│   │
│   └── web/                     # Next.js frontend
│       ├── README.md
│       ├── package.json
│       ├── tsconfig.json
│       ├── next.config.js
│       ├── .eslintrc.json
│       └── app/                  # Next.js app directory
│           ├── layout.tsx       # Root layout
│           ├── page.tsx         # Main page
│           ├── globals.css       # Global styles
│           └── components/
│               ├── SkinGenerator.tsx  # Generation UI
│               └── SkinEditor.tsx      # Editor UI
│
└── outputs/                     # Generated skins (gitignored)
    └── {job_id}/
        ├── skin.png
        └── skin_metadata.json
```

## Key Modules

### `skin_spec.py`
- Defines UV coordinate maps for 64×64 skin textures
- Supports Steve (4px arms) and Alex (3px arms) models
- Base layer regions (must be opaque)
- Overlay layer regions (can have transparency)

### `validator.py`
- Validates skins against Minecraft specifications
- Checks dimensions, opacity, region boundaries
- Automatic repair functions for common issues
- Returns detailed error/warning lists

### `generator.py`
- SDXL pipeline integration
- Prompt enhancement for skin generation
- Multi-candidate generation with validation loop
- Automatic retry until valid skin found

### `api.py`
- FastAPI REST API
- In-memory job queue (v0)
- Background task processing
- CORS enabled for Next.js frontend

### `__main__.py`
- CLI interface for direct generation
- Command-line arguments
- Progress reporting
- File output management

## Entry Points

1. **CLI**: `python -m skin_gen.generate --prompt "..." --n 8`
2. **API Server**: `python -m skin_gen.api` or `uvicorn skin_gen.api:app`
3. **Web Frontend**: `cd apps/web && pnpm dev`

## Data Flow

```
User Prompt
    ↓
[CLI/API] → Generator.generate_validated_skin()
    ↓
SDXL Pipeline (1024×1024)
    ↓
Downsample to 64×64 (nearest-neighbor)
    ↓
Validator.validate()
    ↓
[If invalid] → Repair → Re-validate
    ↓
[If still invalid] → Generate next candidate
    ↓
[If valid] → Save PNG + metadata
    ↓
Return to user (CLI) or API response (web)
```

## Testing

Run tests from `apps/api/`:
```bash
pytest tests/
```

Tests cover:
- UV coordinate correctness
- Validation rules
- Repair functions
- Model differences (Steve vs Alex)
