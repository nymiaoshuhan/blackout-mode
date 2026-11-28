import { OffthreadVideo, staticFile } from "remotion";
import { CLIPS } from "../config";
import { Caption, Placeholder, SceneFade } from "../ui";

export const Compare: React.FC = () => (
  <SceneFade>
    {CLIPS.compare
      ? <OffthreadVideo src={staticFile("clips/compare.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      : <Placeholder file="compare.mp4" what="'All three · same message' with the chip that the untrained model fails right now (check first; currently the power-outage chip): by hand (112 never reached), untrained 2B (no SOS), fine-tuned 2B (all correct). Wi-Fi off. About 18 s." />}
    <Caption at={0.5}>Same message: by hand · untrained 2B · fine-tuned 2B</Caption>
  </SceneFade>
);
