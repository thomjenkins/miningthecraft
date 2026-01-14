"""Setup script for skin-generator-api."""

from setuptools import setup, find_packages

setup(
    name="skin-generator-api",
    version="0.1.0",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "fastapi>=0.104.0",
        "uvicorn[standard]>=0.24.0",
        "pydantic>=2.5.0",
        "python-multipart>=0.0.6",
        "pillow>=10.1.0",
        "numpy>=1.26.0",
        "torch>=2.1.0",
        "diffusers>=0.24.0",
        "accelerate>=0.25.0",
        "transformers>=4.35.0",
    ],
    python_requires=">=3.10",
)
