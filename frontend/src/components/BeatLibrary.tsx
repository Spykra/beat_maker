import { useMemo } from "react";
import type { LibraryBeat } from "../lib/types";

interface BeatLibraryProps {
  beats: LibraryBeat[];
  isLoading: boolean;
  onRefresh: () => void | Promise<void>;
  errorMessage?: string | null;
}

export function BeatLibrary({ beats, isLoading, onRefresh, errorMessage }: BeatLibraryProps) {
  const hasBeats = beats.length > 0;
  const formattedBeats = useMemo(
    () =>
      beats.map((beat) => ({
        ...beat,
        createdLabel: new Date(beat.created_at).toLocaleString(),
      })),
    [beats]
  );

  return (
    <section className="card library-card">
      <header className="section-header">
        <div>
          <h2>Your Beat Library</h2>
          <p className="tagline subtle">Every generated beat is archived for future sessions.</p>
        </div>
        <button
          type="button"
          onClick={() => {
            void onRefresh();
          }}
          disabled={isLoading}
        >
          {isLoading ? "Refreshing..." : "Refresh"}
        </button>
      </header>

      {errorMessage && <p className="empty-state warning-text">{errorMessage}</p>}
      {!hasBeats && !isLoading && !errorMessage && (
        <p className="empty-state">Generate your first beat to populate the library.</p>
      )}
      {isLoading && <p className="empty-state">Loading saved beats...</p>}

      {hasBeats && !isLoading && (
        <div className="library-grid">
          {formattedBeats.map((beat) => (
            <article key={beat.id} className="library-item">
              <div>
                <span className="library-pill">{beat.metadata.genre.toUpperCase()}</span>
                <h3>{beat.metadata.prompt}</h3>
                <p className="library-meta">
                  Created: {beat.createdLabel}
                  <br />
                  Duration: {beat.metadata.duration_seconds}s - Model: {beat.metadata.model_name}
                  <br />
                  Loops: {beat.metadata.loop_count}x
                </p>
              </div>
              <div className="variant-grid">
                <div className="variant-card">
                  <h4>Original</h4>
                  <audio controls src={beat.audio_url} />
                  <a className="button" href={beat.audio_url} download={`beatmaker-${beat.job_id}.${beat.audio_format}`}>
                    Download Original
                  </a>
                </div>
                {beat.optimized_audio_url && (
                  <div className="variant-card">
                    <h4>Optimized</h4>
                    <audio controls src={beat.optimized_audio_url} />
                    <a
                      className="button"
                      href={beat.optimized_audio_url}
                      download={`beatmaker-${beat.job_id}-optimized.${beat.audio_format}`}
                    >
                      Download Optimized
                    </a>
                  </div>
                )}
              </div>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
