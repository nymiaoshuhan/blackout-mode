import { AbsoluteFill } from "remotion";
import { COLORS, REPO_URL } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

// How the model was trained, and why each step is there (MODEL.md "Data" and "Iterations", README "How it was built").
const PIPELINE: [string, string, string][] = [
  ["1 · Define the job", "7 phone tools, 5 rules, answers are tool calls only", "The model decides. It never writes advice or German."],
  ["2 · 20 seeds", "hand-written, English and German", "We set the standard, the teacher scales it."],
  ["3 · Teacher scales up", "GLM-5.3 writes new messages and answers, steered by 3 mutators: danger × request × language", "Every combination gets covered, not just easy ones."],
  ["4 · Validator", "a second LLM re-derives each answer from the rules", "~10 % rejected, 993 rows kept."],
  ["5 · LoRA → 1.2 GB", "Qwen3.5-2B, rank 64, 3 epochs, 4-bit GGUF", "Runs in llama.cpp, no internet."],
];

const PROOF: [string, string, string][] = [
  ["Test set frozen first", "182 held-out messages set aside before any training. One judge scores every model.", COLORS.text],
  ["Level with its teacher", "Untrained 0.38 → fine-tuned 0.904. Teacher GLM-5.3: 0.891 (noise ±0.02). Gemini 3.8 Flash: 0.835.", COLORS.green],
  ["Same gate every round", "Judge ≥ 0.88, 7 demo messages correct 3 of 3 times, 30 real SMS. Every new version must pass before it ships.", COLORS.amber],
];

export const Build: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "64px 100px", gap: 16 }}>
      <Appear><Kicker>How we trained it</Kicker></Appear>
      <Appear at={0.3}><div style={{ fontSize: 56, fontWeight: 800 }}>One job, a frozen test, a strict gate</div></Appear>
      <div style={{ display: "flex", gap: 14, marginTop: 30, alignItems: "stretch" }}>
        {PIPELINE.map(([head, what, why], i) => (
          <Appear key={head} at={1 + i * 0.7} style={{ flex: 1, display: "flex" }}>
            <div style={{ flex: 1, background: COLORS.panel, border: `1px solid ${COLORS.line}`, borderRadius: 18, padding: "22px 22px", display: "flex", flexDirection: "column", gap: 12 }}>
              <div style={{ fontSize: 28, fontWeight: 800, color: i === 4 ? COLORS.green : COLORS.text }}>{head}</div>
              <div style={{ fontSize: 22, color: COLORS.muted, lineHeight: 1.35 }}>{what}</div>
              <div style={{ fontSize: 22, color: COLORS.text, lineHeight: 1.35, marginTop: "auto", borderTop: `1px solid ${COLORS.line}`, paddingTop: 10 }}>{why}</div>
            </div>
          </Appear>
        ))}
      </div>
      <Appear at={4.8}>
        <div style={{ fontSize: 24, letterSpacing: 3, textTransform: "uppercase", fontWeight: 700, marginTop: 36, color: COLORS.muted }}>Measured, not assumed</div>
      </Appear>
      <div style={{ display: "flex", gap: 40, marginTop: 6 }}>
        {PROOF.map(([head, text, color], i) => (
          <Appear key={head} at={5.3 + i * 0.9} style={{ flex: 1 }}>
            <div style={{ fontSize: 34, fontWeight: 800, color }}>{head}</div>
            <div style={{ fontSize: 25, color: COLORS.muted, lineHeight: 1.4, marginTop: 8 }}>{text}</div>
          </Appear>
        ))}
      </div>
      <Appear at={8.5} style={{ marginTop: "auto" }}>
        <div style={{ fontSize: 28, color: COLORS.text, borderTop: `1px solid ${COLORS.line}`, paddingTop: 16 }}>
          Every round and every number: <b>MODEL.md</b> in {REPO_URL}
        </div>
      </Appear>
    </AbsoluteFill>
  </SceneFade>
);
