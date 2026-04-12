export type JobStatus = "pending" | "processing" | "completed" | "failed";
export type StemType = "vocals" | "drums" | "bass" | "other";

export interface Stem {
  id: string;
  stem_type: StemType;
  created_at: string;
}

export interface Job {
  id: string;
  status: JobStatus;
  original_filename: string;
  created_at: string;
  completed_at: string | null;
  error_message: string | null;
  stems: Stem[];
}
