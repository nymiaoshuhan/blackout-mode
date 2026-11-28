import { OffthreadVideo, staticFile } from "remotion";
import { CLIPS } from "../config";
import { Caption, Placeholder, SceneFade } from "../ui";

export const Compare: React.FC = () => (
  <SceneFade>
    {CLIPS.compare
      ? <OffthreadVideo src={staticFile("clips/compare.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "contain" }} />
      : <Placeholder file="compare.mp4" what="The same message, first with 'Untrained 2B', then with 'Fine-tuned 2B'. Same model size, same laptop: only the training differs. About 18 s." />}
    <Caption at={0.5}>Same 2B model, same message: before and after fine-tuning</Caption>
  </SceneFade>
);
