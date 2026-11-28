import { OffthreadVideo, Sequence, staticFile, useVideoConfig } from "remotion";
import { CLIPS } from "../config";
import { Caption, Placeholder, SceneFade } from "../ui";

export const Demo: React.FC = () => {
  const { fps } = useVideoConfig();
  return (
    <SceneFade>
      {CLIPS.demo
        ? <OffthreadVideo src={staticFile("clips/demo.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
        : <Placeholder file="demo.mp4" what="Wi-Fi off on camera, then one unseen panicked message, the actions firing, and the live session panel showing 'disconnected · 0 bytes'. About 40 s." />}
      <Sequence from={0} durationInFrames={8 * fps}><Caption at={0.5}>Wi-Fi off. The model runs on this laptop.</Caption></Sequence>
      <Sequence from={10 * fps} durationInFrames={10 * fps}><Caption at={0.2}>A panicked message the model has never seen</Caption></Sequence>
      <Sequence from={22 * fps} durationInFrames={9 * fps}><Caption at={0.2}>112 call script · SOS with location · battery saver, in about 1 second</Caption></Sequence>
      <Sequence from={32 * fps} durationInFrames={8 * fps}><Caption at={0.2}>0 bytes sent to the internet</Caption></Sequence>
    </SceneFade>
  );
};
