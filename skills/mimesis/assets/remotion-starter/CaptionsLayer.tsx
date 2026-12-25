import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import type { CaptionCue, CaptionMode } from "./types";

export interface CaptionsLayerProps {
  captionMode: CaptionMode;
  captions: CaptionCue[];
  fps: number;
}

/**
 * Floating 2-line burned-in subtitle overlay inside the EBU Title Safe bottom zone.
 * Renders null in "sidecar" and "off" modes so clean-frame pixels stay untouched.
 */
export const CaptionsLayer: React.FC<CaptionsLayerProps> = ({
  captionMode,
  captions,
  fps,
}) => {
  const frame = useCurrentFrame();

  if (captionMode !== "burned_in") {
    return null;
  }

  const currentMs = (frame / fps) * 1000;
  const activeCue = captions.find(
    (cue) => currentMs >= cue.startMs && currentMs < cue.endMs
  );

  if (!activeCue) {
    return null;
  }

  return (
    <AbsoluteFill
      style={{
        justifyContent: "flex-end",
        alignItems: "center",
        paddingBottom: 64,
        paddingLeft: 120,
        paddingRight: 120,
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          maxWidth: 1480,
          textAlign: "center",
          fontFamily: "Inter, system-ui, sans-serif",
          fontSize: 40,
          fontWeight: 600,
          lineHeight: 1.32,
          color: "#F4F1EA",
          textShadow: "0 2px 12px rgba(0, 0, 0, 0.85), 0 0 2px rgba(0, 0, 0, 0.95)",
          whiteSpace: "pre-line",
        }}
      >
        {activeCue.text}
      </div>
    </AbsoluteFill>
  );
};
