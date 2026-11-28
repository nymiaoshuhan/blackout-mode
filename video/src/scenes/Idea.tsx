import { AbsoluteFill } from "remotion";
import { COLORS } from "../config";
import { Appear, Kicker, SceneFade } from "../ui";

const ACTIONS = [
  ["📞", "112 call script", "the five W's, read aloud in German"],
  ["🆘", "SOS + location", "queued by SMS, 5 s to cancel"],
  ["📖", "Official guide card", "BBK and Red Cross text, never AI advice"],
  ["🔦", "SOS light", "··· ––– ··· on the flashlight"],
  ["🔋", "Battery saver", "when the battery is low"],
  ["⏱", "Check-in timer", "alerts family if you stop answering"],
];

export const Idea: React.FC = () => (
  <SceneFade>
    <AbsoluteFill style={{ padding: "110px 140px", gap: 30 }}>
      <Appear><Kicker>Blackout Mode</Kicker></Appear>
      <Appear at={0.4}>
        <div style={{ fontSize: 76, fontWeight: 800, lineHeight: 1.08, maxWidth: 1500 }}>
          One message in. The right actions out. <span style={{ color: COLORS.green }}>A phone-sized model. Zero internet.</span>
        </div>
      </Appear>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 24, marginTop: 30 }}>
        {ACTIONS.map(([icon, title, sub], i) => (
          <Appear key={title} at={2 + i * 0.45}>
            <div style={{ background: COLORS.panel, border: `1px solid ${COLORS.line}`, borderRadius: 24, padding: "30px 32px" }}>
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
