import React from "react";
import { Composition } from "remotion";
import timelineData from "./data/timeline.json";
import captionsData from "./data/captions.json";
import { LessonComposition } from "./LessonComposition";
import type { CaptionCue, Timeline } from "./types";

const timeline = timelineData as Timeline;
const captions = captionsData as CaptionCue[];

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id={timeline.meta.compositionId || timeline.slug}
      component={LessonComposition}
      durationInFrames={Math.max(1, timeline.totalFrames)}
      fps={timeline.fps}
      width={timeline.width}
      height={timeline.height}
      defaultProps={{
        timeline,
        captions,
      }}
    />
  );
};
