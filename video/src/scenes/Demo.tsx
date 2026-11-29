import { OffthreadVideo, Sequence, staticFile, useVideoConfig } from "remotion";

import { CLIPS } from "../config";
import { Caption, Placeholder, SceneFade } from "../ui";

/** Covers the clip's "GPU" row in the live-session sidebar with the sidebar's own background (rgb 19,24,32):
 *  the demo is about the model, not the laptop's graphics card. Coordinates are in the 1920x1080 frame. */
export const HideGpu: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, background: "rgb(19,24,32)" }} />
);

export const Demo: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <SceneFade>
      {CLIPS.demo
        ? <OffthreadVideo src={staticFile("clips/demo.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
        : <Placeholder file="demo.mp4" what="Wi-Fi off on camera, then one unseen panicked message, the actions firing, and the live session panel showing 'disconnected · 0 bytes'. About 40 s." />}
      {CLIPS.demo && <HideGpu x={564} y={651} w={346} h={31} />}
      {/* Clip timing: message sent at 3 s, SOS countdown 4-8.5 s, SOS queued at 9 s, German 112 card scrolls 12-24 s.
          The scene is 22 s, so the clip's tail is cut. Narration cues: tools/voiceover.py. */}
      <Sequence from={0} durationInFrames={3 * fps}><Caption at={0.2}>Wi-Fi off. The model runs on this laptop.</Caption></Sequence>
      <Sequence from={3 * fps} durationInFrames={6 * fps}><Caption at={0.1}>A message the model has never seen</Caption></Sequence>
      <Sequence from={9 * fps} durationInFrames={7 * fps}><Caption at={0.1}>SOS with location · German 112 phrases, in about 1 second</Caption></Sequence>
      <Sequence from={16 * fps} durationInFrames={6 * fps}><Caption at={0.2}>0 bytes sent to the internet</Caption></Sequence>
    </SceneFade>
  );
};
