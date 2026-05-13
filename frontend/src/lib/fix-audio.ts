type FixAudioInput = File | { sourcePath: string };
const FIX_TIMEOUT_MS = 120_000;

export interface FixAudioResult {
  fixed_path: string;
  fixed_analysis?: Record<string, unknown>;
  fixed_score?: number;
  applied_fixes?: string[];
  issues?: Array<Record<string, unknown>>;
  fixed_issues?: Array<Record<string, unknown>>;
}

export async function fixAudio(input: FixAudioInput, genre?: string, aggressive?: boolean): Promise<FixAudioResult> {
  const formData = new FormData();
  if (input instanceof File) {
    formData.append('file', input);
  } else {
    formData.append('source_path', input.sourcePath);
  }
  if (genre) formData.append('genre', genre);
  formData.append('aggressive', aggressive ? 'true' : 'false');
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), FIX_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${apiUrl}/api/fix`, {
      method: 'POST',
      body: formData,
      signal: controller.signal,
    });
  } catch (error) {
    if (error instanceof DOMException && error.name === 'AbortError') {
      throw new Error('Audio correction timed out. Try a shorter file or try again in a moment.');
    }
    throw error;
  } finally {
    window.clearTimeout(timeout);
  }

  if (!response.ok) {
    let detail = '';
    try {
      const payload = await response.json();
      detail = typeof payload.detail === 'string' ? `: ${payload.detail}` : '';
    } catch {
      detail = '';
    }
    throw new Error(`Failed to fix audio (${response.status})${detail}`);
  }
  return response.json();
}

function filenameFromUrl(url: string) {
  const cleanPath = url.split('?')[0].split('#')[0];
  const name = cleanPath.split('/').pop();
  return name ? decodeURIComponent(name) : undefined;
}

export async function downloadFileFromUrl(url: string, filename?: string) {
  const response = await fetch(url);
  if (!response.ok) throw new Error('Failed to download audio');

  const blob = await response.blob();
  const objectUrl = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = objectUrl;
  a.download = filename || filenameFromUrl(url) || 'fixed_track';
  a.style.display = 'none';
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(objectUrl);
}
