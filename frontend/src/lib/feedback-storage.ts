import { v4 as uuidv4 } from 'uuid';
import type { AnalysisFeedback } from "@/lib/types";

export function saveFeedback(feedback: AnalysisFeedback): string {
  const id = uuidv4();
  localStorage.setItem(`feedback_${id}`, JSON.stringify(feedback));
  return id;
}

export function getFeedback(id: string): AnalysisFeedback | null {
  const data = localStorage.getItem(`feedback_${id}`);
  return data ? (JSON.parse(data) as AnalysisFeedback) : null;
}
