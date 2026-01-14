"""
FastAPI service for Minecraft skin generation.
"""

import asyncio
import uuid
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Dict, Optional
import sys
import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

# asyncio.to_thread is available in Python 3.9+
if sys.version_info < (3, 9):
    # Fallback for Python 3.8
    async def to_thread(func, *args, **kwargs):
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, lambda: func(*args, **kwargs))
else:
    to_thread = asyncio.to_thread

from .generator import SkinGenerator
from .skin_spec import SkinModel


class JobStatus(str, Enum):
    """Job status enum."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class GenerateRequest(BaseModel):
    """Request model for skin generation."""
    prompt: str = Field(..., min_length=1, max_length=500)
    model: str = Field(default="steve", pattern="^(steve|alex)$")
    num_candidates: int = Field(default=8, ge=1, le=20)


class JobResponse(BaseModel):
    """Response model for job status."""
    job_id: str
    status: JobStatus
    created_at: datetime
    completed_at: Optional[datetime] = None
    result_path: Optional[str] = None
    error: Optional[str] = None
    metadata: Optional[Dict] = None


# In-memory job store (replace with Redis in production)
_job_store: Dict[str, JobResponse] = {}

# Global generator instance (lazy-loaded)
_generator: Optional[SkinGenerator] = None


def get_generator() -> SkinGenerator:
    """Get or create generator instance."""
    global _generator
    if _generator is None:
        _generator = SkinGenerator()
    return _generator


app = FastAPI(
    title="Minecraft Skin Generator API",
    description="Generate and customize Minecraft skins from text prompts",
    version="0.1.0",
)

# CORS middleware for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "ok", "service": "minecraft-skin-generator"}


@app.post("/api/generate", response_model=JobResponse)
async def create_generation_job(request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Create a new skin generation job.
    
    Returns immediately with job_id, processes in background.
    """
    job_id = str(uuid.uuid4())
    output_dir = Path("outputs") / job_id
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create job record
    job = JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        created_at=datetime.now(),
    )
    _job_store[job_id] = job
    
    # Start background task
    background_tasks.add_task(
        process_generation_job,
        job_id=job_id,
        prompt=request.prompt,
        model_str=request.model,
        num_candidates=request.num_candidates,
        output_dir=output_dir,
    )
    
    return job


@app.get("/api/jobs/{job_id}", response_model=JobResponse)
async def get_job_status(job_id: str):
    """Get job status by ID."""
    if job_id not in _job_store:
        raise HTTPException(status_code=404, detail="Job not found")
    return _job_store[job_id]


@app.get("/api/jobs/{job_id}/skin")
async def get_skin_file(job_id: str):
    """Download the generated skin PNG."""
    if job_id not in _job_store:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = _job_store[job_id]
    if job.status != JobStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Job not completed")
    
    if not job.result_path:
        raise HTTPException(status_code=404, detail="Skin file not found")
    
    skin_path = Path(job.result_path)
    if not skin_path.exists():
        raise HTTPException(status_code=404, detail="Skin file not found on disk")
    
    return FileResponse(
        skin_path,
        media_type="image/png",
        filename=f"skin_{job_id}.png",
    )


async def process_generation_job(
    job_id: str,
    prompt: str,
    model_str: str,
    num_candidates: int,
    output_dir: Path,
):
    """
    Process a generation job in the background.
    
    This runs in a background task and updates the job status.
    """
    job = _job_store[job_id]
    job.status = JobStatus.PROCESSING
    
    try:
        # Convert model string to enum
        model = SkinModel.STEVE if model_str == "steve" else SkinModel.ALEX
        
        # Get generator (this will load the model on first use)
        generator = get_generator()
        
        # Generate skin (this is CPU/GPU intensive, run in thread pool)
        def generate():
            return generator.generate_validated_skin(
                prompt=prompt,
                model=model,
                num_candidates=num_candidates,
            )
        
        skin_image, metadata = await to_thread(generate)
        
        if skin_image is None:
            job.status = JobStatus.FAILED
            job.error = f"Failed to generate valid skin after {num_candidates} attempts"
            job.metadata = metadata
            return
        
        # Save skin
        image_path, metadata_path = generator.save_skin(
            skin_image,
            output_dir,
            filename="skin.png",
            metadata=metadata,
        )
        
        # Update job
        job.status = JobStatus.COMPLETED
        job.completed_at = datetime.now()
        job.result_path = str(image_path)
        job.metadata = metadata
        
    except Exception as e:
        job.status = JobStatus.FAILED
        job.error = str(e)
        job.completed_at = datetime.now()


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
