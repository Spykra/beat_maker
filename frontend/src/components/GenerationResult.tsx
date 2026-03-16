import { useMemo } from "react";
import { base64ToBlob } from "../lib/api";
import type { GenerationResponse } from "../lib/types";

interface GenerationResultProps {
  result: GenerationResponse;
  onReset: () => void;
}

export function GenerationResult({ result, onReset }: GenerationResultProps) {
  const audioUrl = useMemo(() => {
    const blob = base64ToBlob(result.audio_b64, "audio/wav");
    return URL.createObjectURL(blob);
  }, [result.audio_b64]);

  const optimizedAudioUrl = useMemo(() => {
    const blob = base64ToBlob(result.optimized_audio_b64, "audio/wav");
    return URL.createObjectURL(blob);
  }, [result.optimized_audio_b64]);

  return (
    <section className="card player-card">
      <div>
        <h2>Your Generated Beat</h2>
        <p className="metadata">
          Prompt: {result.metadata.prompt}
          <br />
          Genre: {result.metadata.genre.toUpperCase()} - Duration: {result.metadata.duration_seconds}s
          <br />
          Model: {result.metadata.model_name} - Loops: {result.metadata.loop_count}x
        </p>
      </div>
      <div className="variant-grid">
        <div className="variant-card">
          <h3>Original</h3>
          <audio controls src={audioUrl} />
          <a className="button" download={`beatmaker-${result.job_id}.wav`} href={audioUrl}>
            Download Original
          </a>
        </div>
        <div className="variant-card">
          <h3>Optimized</h3>
          <audio controls src={optimizedAudioUrl} />
          <a
            className="button"
            download={`beatmaker-${result.job_id}-optimized.wav`}
            href={optimizedAudioUrl}
          >
            Download Optimized
          </a>
        </div>
      </div>
      <button type="button" className="button" onClick={onReset}>
        Generate Another
      </button>
      {result.warnings.length > 0 && (
        <div className="warning">Warnings: {result.warnings.join(", ")}</div>
      )}
    </section>
  );
}
