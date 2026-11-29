import { AbsoluteFill } from "remotion";
import { COLORS, REPO_URL } from "../config";
import { Appear, SceneFade } from "../ui";

// Partner technologies and what each did (README "Partner technologies").
const PARTNERS: [string, string][] = [
  ["distil labs", "training data, fine-tuning, evaluation"],
  ["Gradium", "German 112 voice that plays offline, voice input, narration"],
  ["Google Gemini", "cloud comparison, data audits, video review"],
  ["F13", "illustrations"],
  ["Aikido", "security scan: 9 issues found, 5 fixed"],
];

export const Close: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", gap: 18, textAlign: "center" }}>
      <Appear><div style={{ fontSize: 96, fontWeight: 800, letterSpacing: -2 }}>Blackout Mode</div></Appear>
      <Appear at={0.5}><div style={{ fontSize: 32, color: COLORS.muted }}>Prototype. Not a replacement for calling 112.</div></Appear>
      <Appear at={1}><div style={{ fontSize: 34 }}>{REPO_URL}</div></Appear>
      <Appear at={1.8}>
        <div style={{ fontSize: 22, letterSpacing: 3, textTransform: "uppercase", color: COLORS.muted, fontWeight: 700, marginTop: 30 }}>Built with</div>
      </Appear>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 300px)", gap: 20, marginTop: 6 }}>
        {PARTNERS.map(([name, what], i) => (
          <Appear key={name} at={2.1 + i * 0.35}>
            <div style={{ background: COLORS.panel, border: `1px solid ${COLORS.line}`, borderRadius: 18, padding: "18px 18px", height: 172 }}>
              <div style={{ fontSize: 30, fontWeight: 800, color: COLORS.green }}>{name}</div>
              <div style={{ fontSize: 21, color: COLORS.muted, marginTop: 8, lineHeight: 1.35 }}>{what}</div>
            </div>
          </Appear>
        ))}
      </div>
      <Appear at={4.2}><div style={{ fontSize: 22, color: COLORS.muted, marginTop: 8 }}>Open source: Qwen3.5-2B · llama.cpp · Remotion</div></Appear>
    </AbsoluteFill>
  </SceneFade>
);
