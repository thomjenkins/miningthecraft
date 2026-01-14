'use client';

import { useState, useRef, useEffect } from 'react';

interface SkinEditorProps {
  skinUrl: string;
  onBack: () => void;
}

export default function SkinEditor({ skinUrl, onBack }: SkinEditorProps) {
  const [model, setModel] = useState<'steve' | 'alex'>('steve');
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const [image, setImage] = useState<HTMLImageElement | null>(null);

  useEffect(() => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.src = skinUrl;
    img.onload = () => {
      setImage(img);
      if (canvasRef.current) {
        const ctx = canvasRef.current.getContext('2d');
        if (ctx) {
          canvasRef.current.width = 64;
          canvasRef.current.height = 64;
          ctx.drawImage(img, 0, 0, 64, 64);
        }
      }
    };
  }, [skinUrl]);

  const handleDownload = () => {
    if (canvasRef.current) {
      const link = document.createElement('a');
      link.download = `minecraft_skin_${model}.png`;
      link.href = canvasRef.current.toDataURL('image/png');
      link.click();
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem', alignItems: 'center' }}>
      <div style={{ display: 'flex', gap: '1rem', alignItems: 'center', width: '100%', justifyContent: 'space-between' }}>
        <button
          onClick={onBack}
          style={{
            padding: '0.5rem 1rem',
            borderRadius: '6px',
            border: '1px solid #333',
            background: '#2a2a2a',
            color: '#e0e0e0',
            cursor: 'pointer',
          }}
        >
          ← Back
        </button>

        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>Model:</span>
            <select
              value={model}
              onChange={(e) => setModel(e.target.value as 'steve' | 'alex')}
              style={{
                padding: '0.5rem',
                borderRadius: '6px',
                border: '1px solid #333',
                background: '#2a2a2a',
                color: '#e0e0e0',
              }}
            >
              <option value="steve">Steve</option>
              <option value="alex">Alex</option>
            </select>
          </label>

          <button
            onClick={handleDownload}
            style={{
              padding: '0.5rem 1rem',
              borderRadius: '6px',
              border: 'none',
              background: '#4a9eff',
              color: 'white',
              cursor: 'pointer',
              fontWeight: '600',
            }}
          >
            Download PNG
          </button>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '2rem', flexWrap: 'wrap', justifyContent: 'center' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center' }}>
          <h2 style={{ fontSize: '1.25rem' }}>2D Texture Editor</h2>
          <div
            style={{
              border: '2px solid #333',
              borderRadius: '8px',
              padding: '1rem',
              background: '#1a1a1a',
            }}
          >
            <canvas
              ref={canvasRef}
              style={{
                imageRendering: 'pixelated',
                width: '512px',
                height: '512px',
                border: '1px solid #444',
              }}
            />
          </div>
          <p style={{ color: '#888', fontSize: '0.9rem' }}>
            Click and drag to edit pixels (coming soon)
          </p>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem', alignItems: 'center' }}>
          <h2 style={{ fontSize: '1.25rem' }}>3D Preview</h2>
          <div
            style={{
              width: '400px',
              height: '400px',
              border: '2px solid #333',
              borderRadius: '8px',
              background: '#1a1a1a',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: '#888',
            }}
          >
            <div style={{ textAlign: 'center' }}>
              <p>3D Preview</p>
              <p style={{ fontSize: '0.9rem', marginTop: '0.5rem' }}>
                (Integrate skinview3d or similar library)
              </p>
              {image && (
                <img
                  src={skinUrl}
                  alt="Skin preview"
                  style={{
                    imageRendering: 'pixelated',
                    width: '128px',
                    height: '128px',
                    marginTop: '1rem',
                  }}
                />
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
