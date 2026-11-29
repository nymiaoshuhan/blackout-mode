import { AbsoluteFill } from "remotion";
import { COLORS } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

// Every row is cited below; full links in SOURCES.md and app/static/guides.json.
const REAL: [string, string, string][] = [
  ["50,000 homes", "Berlin, Jan 2026: grid arson, no power or mobile network for up to 5 days", "1"],
  ["~30 min", "typical battery backup for the mobile network that carries 112 calls", "2"],
  ["9 cards", "official BBK and German Red Cross guidance, quoted word for word, never generated", "3"],
  ["30 real SMS", "sent during real disasters, never trained on: our stress test", "4"],
];

const REFS = [
  "1 Senatsverwaltung für Wirtschaft, Energie und Betriebe Berlin, press release, Jan 2026 (berlin.de)",
  "2 Berlin Senate, answer to written question 19/23917, Sep 2025",
  "3 bbk.bund.de · drk.de, Erste Hilfe",
  "4 Figure Eight, Multilingual Disaster Response Messages (huggingface.co/datasets/community-datasets/disaster_response_messages)",
];

export const Grounding: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "64px 110px", gap: 18 }}>
      <Appear><Kicker>Grounded in the real world</Kicker></Appear>
      <Appear at={0.3}><div style={{ fontSize: 56, fontWeight: 800 }}>Built for an outage that already happened</div></Appear>
      <div style={{ display: "flex", flexDirection: "column", gap: 34, marginTop: 40 }}>
        {REAL.map(([big, text, sup], i) => (
          <Appear key={big} at={0.9 + i * 0.8}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 40 }}>
              <div style={{ width: 380, flexShrink: 0, whiteSpace: "nowrap", fontSize: 54, fontWeight: 800, color: COLORS.amber }}>{big}</div>
              <div style={{ fontSize: 34, color: COLORS.muted, lineHeight: 1.3 }}>
                {text}
                <sup style={{ fontSize: 22, color: COLORS.text, marginLeft: 4 }}>{sup}</sup>
              </div>
            </div>
          </Appear>
        ))}
      </div>
      <Appear at={4.4} style={{ marginTop: "auto" }}>
        <div style={{ fontSize: 18, color: COLORS.muted, lineHeight: 1.5, borderTop: `1px solid ${COLORS.line}`, paddingTop: 12 }}>
          {REFS.map((r) => <div key={r}>{r}</div>)}
        </div>
      </Appear>
    </AbsoluteFill>
  </SceneFade>
);
