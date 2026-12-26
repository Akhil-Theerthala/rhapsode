import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { AudioTrack } from "./AudioTrack";
import { CaptionsLayer } from "./CaptionsLayer";
import { SceneVisual } from "./SceneVisual";
import type { CaptionCue, Timeline, TimelineLine, TimelineScene } from "./types";

export type LessonCompositionProps = {
  timeline: Timeline;
  captions: CaptionCue[];
  dialogueOnly?: boolean;
};

const findActiveScene = (scenes: TimelineScene[], frame: number): TimelineScene | null => {
  for (let i = scenes.length - 1; i >= 0; i -= 1) {
    const scene = scenes[i];
    if (frame >= scene.startFrame && frame < scene.endFrame) {
      return scene;
    }
  }
  return scenes[scenes.length - 1] ?? null;
};

const findActiveLine = (lines: TimelineLine[], frame: number): TimelineLine | null => {
  for (const line of lines) {
    if (frame >= line.startFrame && frame < line.endFrame) {
      return line;
    }
  }
  return lines[lines.length - 1] ?? null;
};

/**
 * Clean-frame (Zero-HUD) lesson stage.
 * Renders only the active visual explanation, absolute-timeline audio mix,
 * and optional burned-in captions strictly when timeline.captionMode === "burned_in".
 */
export const LessonComposition: React.FC<LessonCompositionProps> = ({
  timeline,
  captions,
  dialogueOnly = false,
}) => {
  const frame = useCurrentFrame();
  const activeScene = findActiveScene(timeline.scenes, frame);
  const activeLine = findActiveLine(timeline.lines, frame);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#11161D",
        color: "#F4F1EA",
        overflow: "hidden",
      }}
    >
      <SceneVisual
        timeline={timeline}
        scene={activeScene}
        line={activeLine}
      />

      <AudioTrack timeline={dialogueOnly ? {...timeline, roomTone: null, sfxEvents: []} : timeline} />

      {timeline.captionMode === "burned_in" ? (
        <CaptionsLayer
          captionMode={timeline.captionMode}
          captions={captions}
          fps={timeline.fps}
        />
      ) : null}
    </AbsoluteFill>
  );
};
