import type { AnalysisFeedback } from "@/lib/types";

const ANALYZE_TIMEOUT_MS = 120_000;

export async function analyzeAudio(file: File, genre?: string): Promise<AnalysisFeedback> {
  const formData = new FormData();
  formData.append('file', file);
  if (genre) {
    formData.append('genre', genre);
  }
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), ANALYZE_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${apiUrl}/api/analyze`, {
      method: 'POST',
      body: formData,
      signal: controller.signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new Error("Audio analysis timed out. Try a shorter file or try again in a moment.");
    }
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }

  if (!response.ok) {
    let detail = "";
    try {
      const payload = await response.json();
      detail = typeof payload.detail === "string" ? `: ${payload.detail}` : "";
    } catch {
      detail = "";
    }
    throw new Error(`Failed to analyze audio (${response.status})${detail}`);
  }
  return response.json();
}
