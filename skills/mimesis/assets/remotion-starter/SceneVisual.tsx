import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import type { Timeline, TimelineLine, TimelineScene } from "./types";

export interface SceneVisualProps {
  timeline: Timeline;
  scene: TimelineScene | null;
  line: TimelineLine | null;
}

const PRE_CUE_ANTICIPATION_FRAMES = 6;

/**
 * Minimal clean-frame visual stage example.
 * Demonstrates beat-synced pre-cue motion (4-8 frames ahead of cueStartFrame)
 * and EBU Title Safe framing (96px L/R, 54px top, 160px bottom caption buffer).
 * Replace with subject-grounded diagrams and motion choreography for each lesson.
 */
export const SceneVisual: React.FC<SceneVisualProps> = ({ scene, line }) => {
  const frame = useCurrentFrame();

  if (!scene || !line) {
    return null;
  }

  // Trigger visual reveal 6 frames ahead of the spoken cue onset (cueStartFrame).
  const anchorFrame =
    line.cueStartFrame ??
    line.cues[0]?.cueStartFrame ??
    line.cueFrame ??
    line.speechStartFrame;

  const revealStart = Math.max(line.startFrame, anchorFrame - PRE_CUE_ANTICIPATION_FRAMES);
  const revealEnd = Math.max(revealStart + 12, (line.cueFrame ?? anchorFrame) + 4);

  const revealProgress = interpolate(frame, [revealStart, revealEnd], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.16, 1, 0.3, 1),
  });

  const translateY = interpolate(revealProgress, [0, 1], [18, 0]);
  const emphasisOpacity = interpolate(revealProgress, [0, 1], [0.25, 1]);

  return (
    <AbsoluteFill
      style={{
        paddingTop: 54,
        paddingBottom: 160,
        paddingLeft: 96,
        paddingRight: 96,
        justifyContent: "center",
        alignItems: "center",
      }}
    >
      {line.onScreen ? (
        <div
          style={{
            transform: `translateY(${translateY}px)`,
            opacity: emphasisOpacity,
            fontFamily: "Plus Jakarta Sans, Inter, system-ui, sans-serif",
            fontSize: 78,
            fontWeight: 700,
            letterSpacing: "-0.02em",
            lineHeight: 1.12,
            color: "#F4F1EA",
            textAlign: "center",
            fontVariantNumeric: "tabular-nums",
          }}
        >
          {line.onScreen}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
