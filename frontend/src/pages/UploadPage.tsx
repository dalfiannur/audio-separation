import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createJob } from "../services/api";
import { DEMUCS_MODELS, type DemucsModel } from "../types/job";

export default function UploadPage() {
  const navigate = useNavigate();
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [model, setModel] = useState<DemucsModel>("htdemucs");

  const handleFile = useCallback(
    async (file: File) => {
      setError(null);
      setUploading(true);
      try {
        const job = await createJob(file, model);
        navigate(`/jobs/${job.id}`);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Upload failed");
      } finally {
        setUploading(false);
      }
    },
    [navigate, model],
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  const onFileSelect = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) handleFile(file);
    },
    [handleFile],
  );

  return (
    <div className="flex min-h-screen flex-col items-center justify-center p-8">
      <h1 className="mb-8 text-4xl font-bold">Stem Separator</h1>
      <p className="mb-8 text-gray-500">
        Upload a music track to separate it into vocals, drums, bass, and other.
      </p>

      <div className="mb-6 w-full max-w-lg">
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Model
        </label>
        <select
          value={model}
          onChange={(e) => setModel(e.target.value as DemucsModel)}
          className="w-full rounded-lg border border-gray-300 bg-white px-4 py-2 text-gray-900 focus:border-blue-500 focus:outline-none"
        >
          {DEMUCS_MODELS.map((m) => (
            <option key={m} value={m}>
              {m}
            </option>
          ))}
        </select>
      </div>

      <div
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={onDrop}
        className={`flex w-full max-w-lg cursor-pointer flex-col items-center rounded-xl border-2 border-dashed p-12 transition ${
          dragging
            ? "border-blue-500 bg-blue-50"
            : "border-gray-300 hover:border-gray-400"
        }`}
      >
        {uploading ? (
          <p className="text-gray-500">Uploading...</p>
        ) : (
          <>
            <p className="mb-4 text-lg">Drag and drop an audio file here</p>
            <label className="cursor-pointer rounded-lg bg-blue-600 px-6 py-2 text-white hover:bg-blue-700">
              Or choose a file
              <input
                type="file"
                accept="audio/*"
                className="hidden"
                onChange={onFileSelect}
              />
            </label>
          </>
        )}
      </div>

      {error && <p className="mt-4 text-red-500">{error}</p>}
    </div>
  );
}
