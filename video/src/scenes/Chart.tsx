import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS, SCORES } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

const BAR = { ours: COLORS.green, cloud: "#5b6172", small: "#2f7d57", base: COLORS.gray };

export const Chart: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <SceneFade>
      <AbsoluteFill style={{ padding: "70px 140px", gap: 14 }}>
        <Appear><Kicker>Accuracy on 182 held-out emergency messages · same LLM judge</Kicker></Appear>
        <Appear at={0.3}><div style={{ fontSize: 64, fontWeight: 800 }}>A 1.2 GB model that keeps up with the cloud</div></Appear>
        <div style={{ display: "flex", flexDirection: "column", gap: 12, marginTop: 20 }}>
          {SCORES.map((s, i) => {
            const grow = spring({ frame: frame - (1.2 + i * 0.35) * fps, fps, config: { damping: 200 }, durationInFrames: fps * 1.2 });
            const ours = s.kind === "ours";
            return (
              <div key={s.name} style={{ display: "grid", gridTemplateColumns: "520px 1fr 120px", alignItems: "center", gap: 28, opacity: Math.min(1, grow * 3) }}>
                <div>
                  <div style={{ fontSize: 34, fontWeight: ours ? 800 : 600, color: s.kind === "base" ? COLORS.muted : COLORS.text }}>{s.name}</div>
                  <div style={{ fontSize: 24, color: COLORS.muted }}>{s.note}</div>
                </div>
                <div style={{ height: 34, background: "#1b1e26", borderRadius: 17, overflow: "hidden" }}>
                  <div style={{ height: "100%", width: `${s.score * 100 * grow}%`, background: BAR[s.kind], borderRadius: 17 }} />
                </div>
                <div style={{ fontSize: 38, fontWeight: 700, fontVariantNumeric: "tabular-nums", color: ours ? COLORS.green : COLORS.text }}>
                  {(s.score * grow).toFixed(3)}
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ display: "flex", gap: 28, marginTop: 30 }}>
          <Appear at={5}><Pill color={COLORS.green}>Fine-tuning: 0.38 → 0.90</Pill></Appear>
          <Appear at={7}><Pill color={COLORS.text}>Level with its teacher, offline</Pill></Appear>
          <Appear at={9}><Pill color={COLORS.text}>Above Gemini and GPT on this task</Pill></Appear>
        </div>
        <Appear at={11}>
          <div style={{ fontSize: 24, color: COLORS.muted, marginTop: 18, lineHeight: 1.45 }}>
            Judge: zai.glm-5.3-low-thinking, identical system prompt and tool schema for every model. Rule-based exact tool-call check on the same 182 rows:
            ours 0.934 · Gemini 4 Hydrogen 0.929 · Gemini 4 Neon 0.890 · 0 missed SOS for ours.
          </div>
        </Appear>
      </AbsoluteFill>
    </SceneFade>
  );
};

const Pill: React.FC<{ color: string; children: React.ReactNode }> = ({ color, children }) => (
  <div style={{ border: `2px solid ${color}`, color, borderRadius: 999, padding: "12px 28px", fontSize: 32, fontWeight: 700 }}>{children}</div>
);
