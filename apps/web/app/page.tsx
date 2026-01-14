'use client';

import { useState, useEffect } from 'react';
import SkinGenerator from './components/SkinGenerator';
import SkinEditor from './components/SkinEditor';

type JobStatus = 'pending' | 'processing' | 'completed' | 'failed';

interface Job {
  job_id: string;
  status: JobStatus;
  created_at: string;
  completed_at?: string;
  result_path?: string;
  error?: string;
}

export default function Home() {
  const [currentJob, setCurrentJob] = useState<Job | null>(null);
  const [skinUrl, setSkinUrl] = useState<string | null>(null);

  const handleGenerate = async (jobId: string) => {
    setCurrentJob({ job_id: jobId, status: 'pending', created_at: new Date().toISOString() });
    setSkinUrl(null);
  };

  const pollJobStatus = async (jobId: string) => {
    const poll = async () => {
      try {
        const res = await fetch(`/api/jobs/${jobId}`);
        const job: Job = await res.json();
        setCurrentJob(job);

        if (job.status === 'completed' && job.result_path) {
          setSkinUrl(`/api/jobs/${jobId}/skin`);
          return true;
        } else if (job.status === 'failed') {
          return true;
        }
        return false;
      } catch (error) {
        console.error('Error polling job:', error);
        return false;
      }
    };

    // Poll every 2 seconds
    const interval = setInterval(async () => {
      const done = await poll();
      if (done) {
        clearInterval(interval);
      }
    }, 2000);

    // Initial poll
    await poll();
  };

  useEffect(() => {
    if (currentJob && currentJob.status !== 'completed' && currentJob.status !== 'failed') {
      pollJobStatus(currentJob.job_id);
    }
  }, [currentJob?.job_id]);

  return (
    <main style={{ minHeight: '100vh', padding: '2rem' }}>
      <div style={{ maxWidth: '1200px', margin: '0 auto' }}>
        <h1 style={{ fontSize: '2.5rem', marginBottom: '1rem', textAlign: 'center' }}>
          Minecraft Skin Generator
        </h1>
        <p style={{ textAlign: 'center', marginBottom: '2rem', color: '#888' }}>
          Generate and customize Minecraft skins from text prompts
        </p>

        {!skinUrl ? (
          <SkinGenerator onGenerate={handleGenerate} job={currentJob} />
        ) : (
          <SkinEditor skinUrl={skinUrl} onBack={() => setSkinUrl(null)} />
        )}
      </div>
    </main>
  );
}
