import { OffthreadVideo, staticFile } from "remotion";
import { CLIPS } from "../config";
import { Caption, Placeholder, SceneFade } from "../ui";

export const Compare: React.FC = () => (
  <SceneFade>
    {CLIPS.compare
      ? <OffthreadVideo src={staticFile("clips/compare.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      : <Placeholder file="compare.mp4" what="'All three · same message' with a chip the untrained model fails (check first; currently the fire or power chip): by hand (112 can't understand you), untrained 2B (red), fine-tuned 2B (all correct). Wi-Fi off. About 18 s." />}
    <Caption at={0.5}>Same message: by hand · untrained 2B · fine-tuned 2B</Caption>
  </SceneFade>
);
