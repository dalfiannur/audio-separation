import type { Job } from "../types/job";

const BASE = "/api";

export async function createJob(file: File, modelName: string): Promise<Job> {
  const form = new FormData();
  form.append("file", file);
  form.append("model_name", modelName);
  const res = await fetch(`${BASE}/jobs`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`Upload failed: ${res.statusText}`);
  return res.json();
}

export async function getJob(id: string): Promise<Job> {
  const res = await fetch(`${BASE}/jobs/${id}`);
  if (!res.ok) throw new Error(`Failed to fetch job: ${res.statusText}`);
  return res.json();
}

export function subscribeToJob(
  id: string,
  onMessage: (data: { status: string; error?: string }) => void,
): EventSource {
  const es = new EventSource(`${BASE}/jobs/${id}/events`);
  es.onmessage = (e) => onMessage(JSON.parse(e.data));
  return es;
}

export function stemDownloadUrl(jobId: string, stemType: string): string {
  return `${BASE}/jobs/${jobId}/stems/${stemType}`;
}

export function allStemsDownloadUrl(jobId: string): string {
  return `${BASE}/jobs/${jobId}/stems/download`;
}
