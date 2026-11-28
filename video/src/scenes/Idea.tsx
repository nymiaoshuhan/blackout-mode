import { AbsoluteFill } from "remotion";
import { COLORS } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

const ACTIONS = [
  ["📞", "German 112 phrases", "checked German with pronunciation"],
  ["🆘", "SOS + location", "queued by SMS, 5 s to cancel"],
  ["📖", "Official guide card", "BBK & Red Cross, EN + DE"],
  ["🔦", "SOS light", "··· ––– ··· on the flashlight"],
  ["🔋", "Battery saver", "when the battery is low"],
  ["⏱", "Check-in timer", "alerts family if you stop answering"],
];

export const Idea: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "80px 140px", gap: 24 }}>
      <Appear><Kicker>Blackout Mode</Kicker></Appear>
      <Appear at={0.4}>
        <div style={{ fontSize: 64, fontWeight: 800, lineHeight: 1.08, maxWidth: 1600 }}>
          Type it in English. Get the right actions, and the German words for 112. <span style={{ color: COLORS.green }}>A 1.2 GB model plus the Germany pack. Zero internet.</span>
        </div>
      </Appear>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 22, marginTop: 16 }}>
        {ACTIONS.map(([icon, title, sub], i) => (
          <Appear key={title} at={2 + i * 0.45}>
            <div style={{ background: COLORS.panel, border: `1px solid ${COLORS.line}`, borderRadius: 24, padding: "22px 30px" }}>
              <div style={{ fontSize: 50 }}>{icon}</div>
              <div style={{ fontSize: 36, fontWeight: 700, marginTop: 10 }}>{title}</div>
              <div style={{ fontSize: 26, color: COLORS.muted, marginTop: 6 }}>{sub}</div>
            </div>
          </Appear>
        ))}
      </div>
    </AbsoluteFill>
  </SceneFade>
);
