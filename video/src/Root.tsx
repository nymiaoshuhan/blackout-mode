import { Composition } from "remotion";
import { FPS, SCENES } from "./config";
import { Video } from "./Video";

const TOTAL = Object.values(SCENES).reduce((a, b) => a + b, 0) * FPS;

export const Root: React.FC = () => (
  <Composition id="BlackoutMode" component={Video} durationInFrames={TOTAL} fps={FPS} width={1920} height={1080} />
);
