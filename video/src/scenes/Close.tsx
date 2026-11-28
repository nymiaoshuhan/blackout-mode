import { AbsoluteFill } from "remotion";
import { COLORS, REPO_URL } from "../config";
import { Appear, SceneFade } from "../ui";

export const Close: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 28, textAlign: "center" }}>
      <Appear><div style={{ fontSize: 110, fontWeight: 800, letterSpacing: -2 }}>Blackout Mode</div></Appear>
      <Appear at={0.6}><div style={{ fontSize: 44, color: COLORS.green, fontWeight: 700 }}>1.2 GB · ~1 s on a laptop GPU · 0 bytes to the internet</div></Appear>
      <Appear at={1.4}><div style={{ fontSize: 32, color: COLORS.muted }}>Prototype. Not a replacement for calling 112.</div></Appear>
      <Appear at={2.2}><div style={{ fontSize: 34, marginTop: 20 }}>{REPO_URL}</div></Appear>
      <Appear at={2.8}><div style={{ fontSize: 26, color: COLORS.muted }}>distil labs (fine-tuning) · F13 (vector illustrations) · Gemini 4 (cloud comparison)</div></Appear>
    </AbsoluteFill>
  </SceneFade>
);
