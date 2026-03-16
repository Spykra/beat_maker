import { useCallback, useEffect, useState } from "react";
import { GenerationForm } from "./components/GenerationForm";
import { GenerationResult } from "./components/GenerationResult";
import { BeatLibrary } from "./components/BeatLibrary";
import { fetchBeats, generateBeat } from "./lib/api";
import type { GenerationResponse, GenreOption, LibraryBeat } from "./lib/types";

export default function App() {
  const [genre, setGenre] = useState<GenreOption>("hip hop");
  const [prompt, setPrompt] = useState("");
  const [result, setResult] = useState<GenerationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [libraryBeats, setLibraryBeats] = useState<LibraryBeat[]>([]);
  const [libraryError, setLibraryError] = useState<string | null>(null);
  const [isLibraryLoading, setIsLibraryLoading] = useState(true);

  const loadLibrary = useCallback(async () => {
    try {
      setLibraryError(null);
      setIsLibraryLoading(true);
      const beats = await fetchBeats();
      setLibraryBeats(beats);
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Unable to load saved beats at the moment.";
      setLibraryError(message);
    } finally {
      setIsLibraryLoading(false);
    }
  }, []);

  useEffect(() => {
    loadLibrary().catch(() => {
      /* handled in loadLibrary */
    });
  }, [loadLibrary]);

  const handleSubmit = useCallback(async () => {
    setIsGenerating(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("genre", genre);
      formData.append("prompt", prompt);
      const response = await generateBeat(formData);
      setResult(response);
      await loadLibrary();
    } catch (err) {
      const message =
        err instanceof Error ? err.message : "Unable to generate beat. Try again later.";
      setError(message);
    } finally {
      setIsGenerating(false);
    }
  }, [genre, prompt, loadLibrary]);

  const handleReset = useCallback(() => {
    setResult(null);
    setPrompt("");
    setError(null);
  }, []);

  return (
    <div className="app-container">
      <header className="header">
        <div>
          <h1>Beat Maker</h1>
          <p className="tagline">
            Craft original beats from genres and descriptive prompts using open MusicGen models.
          </p>
        </div>
      </header>

      <GenerationForm
        genre={genre}
        prompt={prompt}
        isGenerating={isGenerating}
        onGenreChange={setGenre}
        onPromptChange={setPrompt}
        onSubmit={handleSubmit}
      />

      {error && (
        <div className="card warning">
          <strong>Generation error:</strong> {error}
        </div>
      )}

      {result && <GenerationResult result={result} onReset={handleReset} />}

      <BeatLibrary
        beats={libraryBeats}
        isLoading={isLibraryLoading}
        onRefresh={loadLibrary}
        errorMessage={libraryError}
      />
    </div>
  );
}
