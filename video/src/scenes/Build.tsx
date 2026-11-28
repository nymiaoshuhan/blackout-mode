import { AbsoluteFill } from "remotion";
import { COLORS } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

const STEPS = [
  ["20", "hand-written seed examples, 7 tools, English and German"],
  ["1,013", "rows written by the GLM-5.3 teacher, ~90 % kept by a validator"],
  ["Qwen3.5-2B", "LoRA fine-tune on distil labs, 3 epochs"],
  ["1.2 GB", "4-bit GGUF, served by llama.cpp on a laptop GPU"],
  ["~1 s", "per answer on a laptop RTX 4060, with no internet"],
];

// The iteration that did not help: kept honest on screen.
const ROLLBACK = "Iteration 2: +400 rows against invented facts. Invented facts in 81 SMS fell 28 → 18, but the score fell 0.904 → 0.857. Rolled back.";

export const Build: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "80px 140px", gap: 22 }}>
      <Appear><Kicker>How we built it</Kicker></Appear>
      <Appear at={0.3}><div style={{ fontSize: 64, fontWeight: 800 }}>From 20 examples to an offline model in an afternoon</div></Appear>
      <div style={{ display: "flex", flexDirection: "column", gap: 18, marginTop: 20 }}>
        {STEPS.map(([big, text], i) => (
          <Appear key={big} at={1.2 + i * 0.9}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 36 }}>
              <div style={{ width: 420, flexShrink: 0, whiteSpace: "nowrap", fontSize: 58, fontWeight: 800, color: i === 3 ? COLORS.green : COLORS.text }}>{big}</div>
              <div style={{ fontSize: 36, color: COLORS.muted }}>{text}</div>
            </div>
          </Appear>
        ))}
      </div>
      <Appear at={6.2}>
        <div style={{ fontSize: 30, color: COLORS.amber, marginTop: 18, lineHeight: 1.4 }}>{ROLLBACK}</div>
      </Appear>
      <Appear at={7.4}>
        <div style={{ fontSize: 30, color: COLORS.muted, lineHeight: 1.4 }}>Training data is synthetic. Stress test on 30 real disaster SMS, never trained on: 2 of 2 life-threatening caught, 5 false alarms on 28 (preliminary).</div>
      </Appear>
    </AbsoluteFill>
  </SceneFade>
);
