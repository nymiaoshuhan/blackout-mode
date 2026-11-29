// Everything you are likely to edit before rendering lives here.

export const FPS = 30;

// Seconds per scene. Total must stay at or under 120 (the 2-minute limit); currently 119.
export const SCENES = {
  hook: 11,
  idea: 10,
  demo: 22,
  compare: 18,
  chart: 14,
  build: 14,
  grounding: 8,
  phones: 13,
  close: 9,
};

// Put your screen recordings in public/clips/ and switch these to true.
//   demo.mp4    : Wi-Fi off, one unseen message, the actions firing, the live session panel (40 s)
//   compare.mp4 : "All three · same message" with the fire chip: by hand, untrained 2B, fine-tuned 2B (18 s)
export const CLIPS = { demo: true, compare: true };

export const REPO_URL = "github.com/nymiaoshuhan/blackout-mode";

// Accuracy on the 182 held-out messages, same LLM judge (charts/scores.csv).
export const SCORES: { name: string; note: string; score: number; kind: "ours" | "cloud" | "small" | "base" }[] = [
  { name: "Qwen3.5-2B, fine-tuned", note: "1.2 GB · offline", score: 0.904, kind: "ours" },
  { name: "GLM-5.3 (teacher)", note: "cloud", score: 0.891, kind: "cloud" },
  { name: "Gemini 3.8 Flash", note: "cloud", score: 0.835, kind: "cloud" },
  { name: "Qwen3-0.6B, fine-tuned", note: "offline", score: 0.787, kind: "small" },
  { name: "GPT-6.2 Sol", note: "cloud", score: 0.6, kind: "cloud" },
  { name: "Qwen3.5-2B, untrained", note: "before training", score: 0.383, kind: "base" },
  { name: "Qwen3-0.6B, untrained", note: "before training", score: 0.27, kind: "base" },
];

export const COLORS = {
  bg: "#0d0e12",
  panel: "#16181f",
  line: "#262a35",
  text: "#e9ebf1",
  muted: "#8b90a0",
  red: "#e5484d",
  green: "#30a46c",
  amber: "#f5a524",
  gray: "#3a3f4c",
};

export const FONT = 'Inter, "Segoe UI", system-ui, -apple-system, sans-serif';
