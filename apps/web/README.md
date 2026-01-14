# Skin Generator Web

Next.js frontend for the Minecraft Skin Generator.

## Setup

```bash
pnpm install
```

## Development

```bash
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Features

- Text prompt input for skin generation
- Real-time job status polling
- 2D texture editor (canvas-based)
- 3D preview placeholder (ready for skinview3d integration)
- PNG export functionality

## API Integration

The frontend communicates with the FastAPI backend running on `http://localhost:8000`. The Next.js config includes a rewrite rule to proxy `/api/*` requests to the backend.
