export const GENRE_OPTIONS = [
  { value: "pop", label: "Pop" },
  { value: "rock", label: "Rock" },
  { value: "hiphop", label: "Hip-Hop" },
  { value: "electronic", label: "Electronic" },
  { value: "dubstep", label: "Dubstep" },
  { value: "jazz", label: "Jazz" },
  { value: "classical", label: "Classical" },
  { value: "funk", label: "Funk" },
  { value: "other", label: "Other" },
] as const;

export type GenreValue = (typeof GENRE_OPTIONS)[number]["value"];
