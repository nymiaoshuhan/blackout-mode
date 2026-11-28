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
        <Appear at={0.3}><div style={{ fontSize: 40, color: COLORS.muted }}>Ahr Valley, July 2021</div></Appear>
        <Appear at={1.4}><div style={{ fontSize: 88, fontWeight: 800, lineHeight: 1.05, maxWidth: 1100 }}>Mobile data collapsed. Calls barely got through.</div></Appear>
        <Appear at={4}><div style={{ fontSize: 88, fontWeight: 800, lineHeight: 1.05, maxWidth: 1100, color: COLORS.red }}>People in panic still needed help.</div></Appear>
        <Appear at={7.5}><div style={{ fontSize: 40, color: COLORS.text, maxWidth: 1050, lineHeight: 1.35 }}>No internet to look anything up. Patchy signal. Dying batteries. Seconds to say the right thing.</div></Appear>
      </AbsoluteFill>
    </SceneFade>
  );
};
