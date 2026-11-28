import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "../config";
import { Appear, SceneFade } from "../ui";

export const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const zoom = interpolate(frame, [0, durationInFrames], [1.08, 1.0]);
  return (
    <SceneFade>
      <AbsoluteFill style={{ background: "#fff" }}>
        <Img src={staticFile("f13/hero_rescue.png")} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom})` }} />
      </AbsoluteFill>
      {/* F13 drew the boat on white: darken it into the scene so the white does not glare. */}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(13,14,18,.97) 0%, rgba(13,14,18,.88) 45%, rgba(13,14,18,.55) 100%)" }} />
      <AbsoluteFill style={{ justifyContent: "center", padding: "0 140px", gap: 26 }}>
        <Appear at={0.3}><div style={{ fontSize: 40, color: COLORS.muted }}>Berlin, January 2026</div></Appear>
        <Appear at={1.4}><div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05, maxWidth: 1150 }}>50,000 households. Up to 5 days without power.</div></Appear>
        <Appear at={4}><div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05, maxWidth: 1150, color: COLORS.red }}>Cell sites run about 30 minutes on battery.</div></Appear>
        <Appear at={7.5}><div style={{ fontSize: 38, color: COLORS.text, maxWidth: 1100, lineHeight: 1.35 }}>Berlin in September 2025: 60 hours. The Ahr valley in 2021: 130 cell sites down, 112 overloaded. The phone outlasts the network.</div></Appear>
      </AbsoluteFill>
    </SceneFade>
  );
};
