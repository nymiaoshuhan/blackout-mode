import { AbsoluteFill, Audio, Sequence, Series, staticFile } from "remotion";
import { COLORS, FONT, FPS, SCENES } from "./config";
import { Hook } from "./scenes/Hook";
import { Idea } from "./scenes/Idea";
import { Demo } from "./scenes/Demo";
import { Compare } from "./scenes/Compare";
import { Chart } from "./scenes/Chart";
import { Build } from "./scenes/Build";
import { Grounding } from "./scenes/Grounding";
import { Phones } from "./scenes/Phones";
import { Close } from "./scenes/Close";
// Written by tools/voiceover.py (Gradium TTS): {line id: {scene, at, seconds}}.
import NARRATION from "../public/audio/narration.json";

const ORDER = [
  ["hook", Hook],
  ["idea", Idea],
  ["demo", Demo],
  ["compare", Compare],
  ["chart", Chart],
  ["build", Build],
  ["grounding", Grounding],
  ["phones", Phones],
  ["close", Close],
] as const;

const LINES = Object.entries(NARRATION as Record<string, { scene: string; at: number; seconds: number }>);

export const Video: React.FC = () => (
  <AbsoluteFill style={{ background: COLORS.bg, color: COLORS.text, fontFamily: FONT }}>
    <Series>
      {ORDER.map(([name, Scene]) => (
        <Series.Sequence key={name} durationInFrames={SCENES[name] * FPS}>
          <Scene />
          {LINES.filter(([, l]) => l.scene === name).map(([id, l]) => (
            <Sequence key={id} from={Math.round(l.at * FPS)} durationInFrames={Math.ceil(l.seconds * FPS) + 1}>
              <Audio src={staticFile(`audio/${id}.wav`)} />
            </Sequence>
          ))}
        </Series.Sequence>
      ))}
    </Series>
  </AbsoluteFill>
);
