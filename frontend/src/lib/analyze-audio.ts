export async function analyzeAudio(file: File): Promise<any> {
  const formData = new FormData();
  formData.append('file', file);
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";
  const response = await fetch(`${apiUrl}/analyze`, {
    method: 'POST',
    body: formData,
  });
  if (!response.ok) {
    throw new Error('Failed to analyze audio');
  }
  return response.json();
}
