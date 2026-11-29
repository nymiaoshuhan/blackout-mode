import { AbsoluteFill, OffthreadVideo, Sequence, staticFile } from "remotion";
import { CLIPS, COLORS, FPS } from "../config";
import { Appear, Caption, Placeholder, SceneFade } from "../ui";
import { HideGpu } from "./Demo";

// What each model did on the power-cut chip in compare.mp4 (checked against the clip's frames).
const UNTRAINED = ["SOS to 112 for a power cut", "invented \"15 people\"", "SOS light nobody asked for", "no power-cut guide"];
const OURS = ["power-cut guide", "battery saver at 8 %", "no false alarm"];

const Card: React.FC<{ title: string; items: string[]; ok: boolean }> = ({ title, items, ok }) => (
  <div style={{ flex: 1, background: "rgba(13,14,18,.94)", border: `2px solid ${ok ? COLORS.green : COLORS.red}`, borderRadius: 22, padding: "22px 30px" }}>
    <div style={{ fontSize: 30, fontWeight: 800, color: ok ? COLORS.green : COLORS.red, marginBottom: 10 }}>{title}</div>
    {items.map((t) => (
      <div key={t} style={{ fontSize: 28, lineHeight: 1.45 }}>
        <span style={{ color: ok ? COLORS.green : COLORS.red, fontWeight: 800, marginRight: 12 }}>{ok ? "✓" : "✗"}</span>{t}
      </div>
    ))}
  </div>
);

export const Compare: React.FC = () => (
  <SceneFade>
    {CLIPS.compare
      ? <OffthreadVideo src={staticFile("clips/compare.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      : <Placeholder file="compare.mp4" what="'All three · same message' with a chip the untrained model fails (check first; currently the fire or power chip): by hand (112 can't understand you), untrained 2B (red), fine-tuned 2B (all correct). Wi-Fi off. About 18 s." />}
    {/* The clip's sidebar moves down at 5.0 s, when the answers arrive (measured on the clip's frames). */}
    {CLIPS.compare && <Sequence durationInFrames={5 * FPS}><HideGpu x={242} y={854} w={350} h={30} /></Sequence>}
    {CLIPS.compare && <Sequence from={5 * FPS}><HideGpu x={242} y={873} w={350} h={31} /></Sequence>}
    <AbsoluteFill style={{ justifyContent: "flex-end", padding: "0 60px 40px 640px" }}>
      <Appear at={8.5}>
        <div style={{ display: "flex", gap: 24 }}>
          <Card title="Untrained 2B" items={UNTRAINED} ok={false} />
          <Card title="Fine-tuned 2B · ours" items={OURS} ok />
        </div>
      </Appear>
    </AbsoluteFill>
    <CaptionUntil until={8.4}>Same message on three phones: by hand · untrained 2B · fine-tuned 2B</CaptionUntil>
  </SceneFade>
);

// The opening caption, removed when the scorecard comes in.
const CaptionUntil: React.FC<{ until: number; children: React.ReactNode }> = ({ until, children }) => <Sequence durationInFrames={Math.round(until * FPS)}><Caption at={0.5}>{children}</Caption></Sequence>;
