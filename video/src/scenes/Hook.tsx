import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../config";
import { Appear, SceneFade } from "../ui";

export const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1.08, 1.0]);
  return (
    <SceneFade>
      <AbsoluteFill style={{ background: COLORS.bg }}>
        <Img src={staticFile("f13/hero_phone.png")} style={{ position: "absolute", right: -260, top: 260, width: 900, transform: `scale(${zoom})` }} />
      </AbsoluteFill>
      {/* Keep the text side dark; the SOS phone shows through on the right. */}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(13,14,18,.98) 0%, rgba(13,14,18,.92) 50%, rgba(13,14,18,.35) 100%)" }} />
      <AbsoluteFill style={{ justifyContent: "center", padding: "0 140px", gap: 26 }}>
        <Appear at={0.3}><div style={{ fontSize: 40, color: COLORS.muted }}>Berlin, January 2026 · you're an international student</div></Appear>
        <Appear at={1.4}><div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05, maxWidth: 1150 }}>No power. No network. Up to 5 days.</div></Appear>
        <Appear at={4}><div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05, maxWidth: 1150, color: COLORS.red }}>Something happens in your dorm. You don't speak German.</div></Appear>
        <Appear at={7.5}><div style={{ fontSize: 38, color: COLORS.text, maxWidth: 1100, lineHeight: 1.35 }}>50,000 households went dark. Cell sites run about 30 minutes on battery. No translator, no maps, and 112 answers in German.</div></Appear>
        <Appear at={9}><div style={{ fontSize: 26, color: "#b4b8c4" }}>Sources: berlin.de, THW, Berlin Senate (written question 19/23917), Telekom, Die Rheinpfalz · full list in SOURCES.md</div></Appear>
      </AbsoluteFill>
    </SceneFade>
  );
};
