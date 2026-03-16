export type GenreOption =
  | "hip hop"
  | "trap"
  | "lofi"
  | "pop"
  | "rock"
  | "metal"
  | "edm"
  | "classical"
  | "jazz";

export interface GenerationMetadata {
  prompt: string;
  genre: string;
  duration_seconds: number;
  model_name: string;
  loop_count: number;
}

export interface GenerationResponse {
  job_id: string;
  audio_format: string;
  audio_b64: string;
  optimized_audio_format: string;
  optimized_audio_b64: string;
  sample_rate: number;
  metadata: GenerationMetadata;
  warnings: string[];
  library_entry_id: number;
}

export interface LibraryBeat {
  id: number;
  job_id: string;
  created_at: string;
  audio_format: string;
  sample_rate: number;
  metadata: GenerationMetadata;
  warnings: string[];
  audio_url: string;
  optimized_audio_url?: string | null;
}
