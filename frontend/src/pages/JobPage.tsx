import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  allStemsDownloadUrl,
  getJob,
  stemDownloadUrl,
  subscribeToJob,
} from "../services/api";
import type { Job } from "../types/job";

export default function JobPage() {
  const { id } = useParams<{ id: string }>();
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!id) return;

    getJob(id)
      .then(setJob)
      .catch((e) => setError(e.message));

    const es = subscribeToJob(id, (data) => {
      if (data.error) {
        setError(data.error);
        return;
      }
      // Refetch full job when status changes
      getJob(id).then(setJob);
    });

    return () => es.close();
  }, [id]);

  if (error) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-red-500">{error}</p>
      </div>
    );
  }

  if (!job) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <p className="text-gray-500">Loading...</p>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen flex-col items-center p-8">
      <h1 className="mb-4 text-3xl font-bold">{job.original_filename}</h1>

      <div className="mb-8 flex gap-4">
        <div className="rounded-lg bg-gray-100 px-4 py-2 text-sm">
          Status:{" "}
          <span className="font-semibold capitalize">{job.status}</span>
        </div>
        <div className="rounded-lg bg-gray-100 px-4 py-2 text-sm">
          Model: <span className="font-semibold">{job.model_name}</span>
        </div>
      </div>

      {job.status === "processing" && (
        <div className="mb-8 text-gray-500">
          Separating stems... This may take a few minutes.
        </div>
      )}

      {job.status === "failed" && job.error_message && (
        <div className="mb-8 text-red-500">{job.error_message}</div>
      )}

      {job.status === "completed" && (
        <div className="w-full max-w-lg space-y-4">
          {job.stems.map((stem) => (
            <div
              key={stem.id}
              className="flex items-center justify-between rounded-lg border p-4"
            >
              <span className="text-lg capitalize">{stem.stem_type}</span>
              <div className="flex gap-2">
                <audio
                  controls
                  src={stemDownloadUrl(job.id, stem.stem_type)}
                  className="h-8"
                />
                <a
                  href={stemDownloadUrl(job.id, stem.stem_type)}
                  download
                  className="rounded bg-blue-600 px-3 py-1 text-sm text-white hover:bg-blue-700"
                >
                  Download
                </a>
              </div>
            </div>
          ))}

          <a
            href={allStemsDownloadUrl(job.id)}
            download
            className="mt-4 block w-full rounded-lg bg-green-600 py-3 text-center text-white hover:bg-green-700"
          >
            Download All Stems (ZIP)
          </a>
        </div>
      )}
    </div>
  );
}
