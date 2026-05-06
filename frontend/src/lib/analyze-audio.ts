export async function analyzeAudio(file: File, genre?: string): Promise<any> {
  const formData = new FormData();
  formData.append('file', file);
  if (genre) {
    formData.append('genre', genre);
  }
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  const response = await fetch(`${apiUrl}/api/analyze`, {
    method: 'POST',
    body: formData,
  });
  if (!response.ok) {
    throw new Error('Failed to analyze audio');
  }
  return response.json();
}
