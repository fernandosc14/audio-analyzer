import type { GenreValue } from "@/lib/genres";

export type AudioIssue = {
  type?: string;
  severity?: string;
  message?: string;
  description?: string;
};

export type AudioSuggestion =
  | string
  | {
      title?: string;
      text?: string;
    };

export type AnalysisFeedback = {
  error?: string;
  genre?: GenreValue | "default";
  score?: number;
  score_label?: string;
  source_path?: string;
  source_filename?: string;
  fixed_path?: string;
  fixed_analysis?: Record<string, unknown>;
  fixed_score?: number;
  applied_fixes?: string[];
  features?: Record<string, unknown>;
  metrics?: Record<string, unknown>;
  score_breakdown?: Record<string, unknown>;
  genre_cfg?: Record<string, unknown>;
  issues?: AudioIssue[];
  fixed_issues?: AudioIssue[];
  suggestions?: AudioSuggestion[];
  suggestions_source?: "groq" | "rules" | string;
  ai_suggestions?: AudioSuggestion[];
};
