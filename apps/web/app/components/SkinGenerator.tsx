'use client';

import { useState } from 'react';

interface Job {
  job_id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  created_at: string;
  completed_at?: string;
  result_path?: string;
  error?: string;
}

interface SkinGeneratorProps {
  onGenerate: (jobId: string) => void;
  job: { job_id: string; status: string } | null;
}

export default function SkinGenerator({ onGenerate, job }: SkinGeneratorProps) {
  const [prompt, setPrompt] = useState('');
  const [model, setModel] = useState<'steve' | 'alex'>('steve');
  const [numCandidates, setNumCandidates] = useState(8);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!prompt.trim() || isSubmitting) return;

    setIsSubmitting(true);
    try {
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: prompt.trim(),
          model,
          num_candidates: numCandidates,
        }),
      });

      if (!res.ok) {
        throw new Error('Failed to create job');
      }

      const data = await res.json();
      onGenerate(data.job_id);
    } catch (error) {
      console.error('Error generating skin:', error);
      alert('Failed to start generation. Make sure the API server is running.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const getStatusMessage = () => {
    if (!job) return null;

    switch (job.status) {
      case 'pending':
        return '⏳ Job queued...';
      case 'processing':
        return '🎨 Generating skin (this may take a few minutes)...';
      case 'completed':
        return '✅ Generation complete!';
      case 'failed':
        return `❌ Generation failed: ${job.error || 'Unknown error'}`;
      default:
        return null;
    }
  };

  return (
    <div style={{ maxWidth: '600px', margin: '0 auto' }}>
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <div>
          <label htmlFor="prompt" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
            Describe your skin:
          </label>
          <textarea
            id="prompt"
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="e.g., a red robot with blue eyes"
            rows={3}
            style={{
              width: '100%',
              padding: '0.75rem',
              borderRadius: '8px',
              border: '1px solid #333',
              background: '#2a2a2a',
              color: '#e0e0e0',
              fontSize: '1rem',
              resize: 'vertical',
            }}
            disabled={isSubmitting || (job?.status === 'processing')}
          />
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div>
            <label htmlFor="model" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
              Model:
            </label>
            <select
              id="model"
              value={model}
              onChange={(e) => setModel(e.target.value as 'steve' | 'alex')}
              style={{
                width: '100%',
                padding: '0.75rem',
                borderRadius: '8px',
                border: '1px solid #333',
                background: '#2a2a2a',
                color: '#e0e0e0',
                fontSize: '1rem',
              }}
              disabled={isSubmitting || (job?.status === 'processing')}
            >
              <option value="steve">Steve (Classic)</option>
              <option value="alex">Alex (Slim)</option>
            </select>
          </div>

          <div>
            <label htmlFor="candidates" style={{ display: 'block', marginBottom: '0.5rem', fontWeight: '500' }}>
              Candidates:
            </label>
            <input
              id="candidates"
              type="number"
              min="1"
              max="20"
              value={numCandidates}
              onChange={(e) => setNumCandidates(parseInt(e.target.value) || 8)}
              style={{
                width: '100%',
                padding: '0.75rem',
                borderRadius: '8px',
                border: '1px solid #333',
                background: '#2a2a2a',
                color: '#e0e0e0',
                fontSize: '1rem',
              }}
              disabled={isSubmitting || (job?.status === 'processing')}
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={!prompt.trim() || isSubmitting || (job?.status === 'processing')}
          style={{
            padding: '0.75rem 1.5rem',
            borderRadius: '8px',
            border: 'none',
            background: job?.status === 'processing' ? '#555' : '#4a9eff',
            color: 'white',
            fontSize: '1rem',
            fontWeight: '600',
            cursor: job?.status === 'processing' ? 'not-allowed' : 'pointer',
            opacity: (!prompt.trim() || isSubmitting || job?.status === 'processing') ? 0.5 : 1,
          }}
        >
          {job?.status === 'processing' ? 'Generating...' : 'Generate Skin'}
        </button>
      </form>

      {job && (
        <div
          style={{
            marginTop: '1.5rem',
            padding: '1rem',
            borderRadius: '8px',
            background: '#2a2a2a',
            border: '1px solid #333',
          }}
        >
          <p style={{ margin: 0, color: '#e0e0e0' }}>{getStatusMessage()}</p>
        </div>
      )}
    </div>
  );
}
