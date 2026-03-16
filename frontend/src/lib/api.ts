import axios from "axios";
import { GenerationResponse, LibraryBeat } from "./types";

export async function generateBeat(formData: FormData): Promise<GenerationResponse> {
  const { data } = await axios.post<GenerationResponse>("/api/generate", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
    timeout: 0, // disable client-side timeout; MusicGen can take several minutes on first run
  });
  return data;
}

export function base64ToBlob(base64: string, mimeType: string): Blob {
  const binary = window.atob(base64);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i);
  }
  return new Blob([bytes], { type: mimeType });
}

export async function fetchBeats(): Promise<LibraryBeat[]> {
  const { data } = await axios.get<LibraryBeat[]>("/api/beats");
  return data;
}
