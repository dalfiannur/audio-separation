export type JobStatus = "pending" | "processing" | "completed" | "failed";
export type StemType = "vocals" | "drums" | "bass" | "other" | "guitar" | "piano";

export const DEMUCS_MODELS = [
  "htdemucs",
  "htdemucs_ft",
  "htdemucs_6s",
  "hdemucs_mmi",
  "mdx",
  "mdx_extra",
  "mdx_q",
  "mdx_extra_q",
  "SIG",
] as const;

export type DemucsModel = (typeof DEMUCS_MODELS)[number];

export interface Stem {
  id: string;
  stem_type: StemType;
  created_at: string;
}

export interface Job {
  id: string;
  status: JobStatus;
  model_name: string;
  original_filename: string;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  stems: Stem[];
}
