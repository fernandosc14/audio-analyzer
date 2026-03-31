import { v4 as uuidv4 } from 'uuid';

export function saveFeedback(feedback: any): string {
  const id = uuidv4();
  localStorage.setItem(`feedback_${id}`, JSON.stringify(feedback));
  return id;
}

export function getFeedback(id: string): any | null {
  const data = localStorage.getItem(`feedback_${id}`);
  return data ? JSON.parse(data) : null;
}
