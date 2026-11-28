import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLORS } from "./config";

/** Fades and slides its children in, starting at `at` seconds into the scene. */
export const Appear: React.FC<{ at?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ at = 0, children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - at * fps, fps, config: { damping: 200 } });
  return <div style={{ opacity: p, transform: `translateY(${(1 - p) * 24}px)`, ...style }}>{children}</div>;
};

/** Fades the whole scene out over its last half second, so cuts feel smooth. */
export const SceneFade: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const opacity = interpolate(frame, [0, fps * 0.4, durationInFrames - fps * 0.5, durationInFrames], [0, 1, 1, 0], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return <AbsoluteFill style={{ opacity }}>{children}</AbsoluteFill>;
};

export const Kicker: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ fontSize: 26, letterSpacing: 4, textTransform: "uppercase", color: COLORS.muted, fontWeight: 600 }}>{children}</div>
);

/** Shown instead of a screen recording until the clip is dropped into public/clips/. */
export const Placeholder: React.FC<{ file: string; what: string }> = ({ file, what }) => (
  <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", padding: 120 }}>
    <div style={{ border: `3px dashed ${COLORS.gray}`, borderRadius: 32, padding: "80px 100px", textAlign: "center", maxWidth: 1300 }}>
      <div style={{ fontSize: 34, color: COLORS.muted, marginBottom: 20 }}>Screen recording goes here</div>
      <div style={{ fontSize: 52, fontWeight: 700 }}>public/clips/{file}</div>
      <div style={{ fontSize: 30, color: COLORS.muted, marginTop: 24, lineHeight: 1.4 }}>{what}</div>
    </div>
  </AbsoluteFill>
);

/** A caption bar over footage. */
export const Caption: React.FC<{ children: React.ReactNode; at?: number }> = ({ children, at = 0 }) => (
  <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 60 }}>
    <Appear at={at}>
      <div style={{ background: "rgba(13,14,18,.88)", border: `1px solid ${COLORS.line}`, borderRadius: 18, padding: "18px 34px", fontSize: 38, fontWeight: 600 }}>
        {children}
      </div>
    </Appear>
  </AbsoluteFill>
);
