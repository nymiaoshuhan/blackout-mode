import { AbsoluteFill, Series } from "remotion";
import { COLORS, FONT, FPS, SCENES } from "./config";
import { Hook } from "./scenes/Hook";
import { Idea } from "./scenes/Idea";
import { Demo } from "./scenes/Demo";
import { Compare } from "./scenes/Compare";
import { Chart } from "./scenes/Chart";
import { Build } from "./scenes/Build";
import { Close } from "./scenes/Close";

const ORDER = [
  [SCENES.hook, Hook],
  [SCENES.idea, Idea],
  [SCENES.demo, Demo],
  [SCENES.compare, Compare],
  [SCENES.chart, Chart],
  [SCENES.build, Build],
  [SCENES.close, Close],
] as const;

export const Video: React.FC = () => (
  <AbsoluteFill style={{ background: COLORS.bg, color: COLORS.text, fontFamily: FONT }}>
    <Series>
      {ORDER.map(([seconds, Scene], i) => (
        <Series.Sequence key={i} durationInFrames={seconds * FPS}>
          <Scene />
        </Series.Sequence>
      ))}
    </Series>
  </AbsoluteFill>
);
