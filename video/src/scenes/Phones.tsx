import { AbsoluteFill } from "remotion";
import { COLORS } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

// Measured: llama-server b11669, CPU only (-ngl 0), 2,048 context, one slot, on this laptop: peak RSS 2.06 GB,
// 20.2 tokens/s, a full SOS answer = 94 tokens = 4.7 s. Phone rows are estimates, see MODEL.md "Phones".
const PHONES: [string, string, string][] = [
  ["iPhone 15 Pro · iPhone 16", "8 GB RAM", "~4–8 s"],
  ["Android flagship (Snapdragon 8 Gen 3)", "8–12 GB RAM", "~3–7 s"],
  ["Mid-range Android", "8 GB RAM", "~7–13 s"],
];

const SCALE = [
  ["New country", "a new phrase pack, same model: the model never writes German"],
  ["New model version", "under $15 in data and training"],
  ["One engine", "llama.cpp runs on iOS and Android"],
];

export const Phones: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "64px 110px", gap: 16 }}>
      <Appear><Kicker>Built for phones</Kicker></Appear>
      <Appear at={0.3}><div style={{ fontSize: 56, fontWeight: 800 }}>No GPU needed: 2 GB of memory, an SOS in under 5 s</div></Appear>
      <Appear at={0.9}>
        <div style={{ display: "flex", gap: 60, marginTop: 24, background: COLORS.panel, border: `1px solid ${COLORS.line}`, borderRadius: 20, padding: "22px 34px", alignItems: "baseline" }}>
          <div style={{ fontSize: 24, letterSpacing: 2, textTransform: "uppercase", color: COLORS.green, fontWeight: 700, width: 260 }}>Measured · laptop CPU only</div>
          {[["2.0 GB", "RAM, peak"], ["20", "tokens / s"], ["4.7 s", "full SOS answer"]].map(([big, small]) => (
            <div key={small}><span style={{ fontSize: 48, fontWeight: 800, color: COLORS.green }}>{big}</span> <span style={{ fontSize: 26, color: COLORS.muted }}>{small}</span></div>
          ))}
        </div>
      </Appear>
      <Appear at={3}>
        <div style={{ fontSize: 24, letterSpacing: 2, textTransform: "uppercase", color: COLORS.amber, fontWeight: 700, marginTop: 26 }}>Estimated per SOS · not yet tested on phones</div>
      </Appear>
      {PHONES.map(([name, ram, secs], i) => (
        <Appear key={name} at={3.5 + i * 0.6}>
          <div style={{ display: "grid", gridTemplateColumns: "760px 300px 1fr", fontSize: 34, alignItems: "baseline", borderBottom: `1px solid ${COLORS.line}`, padding: "6px 0" }}>
            <div style={{ fontWeight: 700 }}>{name}</div>
            <div style={{ color: COLORS.muted }}>{ram}</div>
            <div style={{ fontWeight: 800, color: COLORS.amber }}>{secs}</div>
          </div>
        </Appear>
      ))}
      <Appear at={5.6}>
        <div style={{ fontSize: 22, color: COLORS.muted }}>From memory bandwidth: each token reads the 1.2 GB model once. Phones with 4 GB RAM are too small.</div>
      </Appear>
      <div style={{ display: "flex", gap: 40, marginTop: "auto" }}>
        {SCALE.map(([head, text], i) => (
          <Appear key={head} at={7 + i * 0.6} style={{ flex: 1 }}>
            <div style={{ fontSize: 32, fontWeight: 800 }}>{head}</div>
            <div style={{ fontSize: 26, color: COLORS.muted, lineHeight: 1.35, marginTop: 6 }}>{text}</div>
          </Appear>
        ))}
      </div>
    </AbsoluteFill>
  </SceneFade>
);
