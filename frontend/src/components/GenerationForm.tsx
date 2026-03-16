import { FormEvent } from "react";
import type { GenreOption } from "../lib/types";

const GENRES: GenreOption[] = ["hip hop", "trap", "lofi", "pop", "rock", "metal", "edm", "classical", "jazz"];

interface GenerationFormProps {
  genre: GenreOption;
  prompt: string;
  isGenerating: boolean;
  onGenreChange: (genre: GenreOption) => void;
  onPromptChange: (prompt: string) => void;
  onSubmit: () => void;
}

export function GenerationForm({
  genre,
  prompt,
  isGenerating,
  onGenreChange,
  onPromptChange,
  onSubmit,
}: GenerationFormProps) {
  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    onSubmit();
  };

  return (
    <form className="card form-grid" onSubmit={handleSubmit}>
      <h2>Craft Your Beat</h2>
      <div className="inline-controls single">
        <label>
          Genre
          <select
            value={genre}
            onChange={(event) => onGenreChange(event.target.value as GenreOption)}
            required
          >
            {GENRES.map((option) => (
              <option key={option} value={option}>
                {option.toUpperCase()}
              </option>
            ))}
          </select>
        </label>
      </div>
      <label>
        Describe the vibe
        <textarea
          placeholder="E.g. Punchy drums with glossy synth chords and a dreamy outro"
          value={prompt}
          onChange={(event) => onPromptChange(event.target.value)}
        />
      </label>
      <p className="tagline subtle">Output beats run for 12 seconds and are looped twice by the backend.</p>
      <button type="submit" disabled={isGenerating}>
        {isGenerating ? "Generating..." : "Generate Beat"}
      </button>
    </form>
  );
}
