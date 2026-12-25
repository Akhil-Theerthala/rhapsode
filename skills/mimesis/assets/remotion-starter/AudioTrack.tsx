import React from "react";
import { Audio, Sequence, staticFile } from "remotion";
import type { Timeline } from "./types";

export interface AudioTrackProps {
  timeline: Timeline;
}

/** Convert relative attenuation (dB) to Remotion linear amplitude multiplier. */
export const dbToGain = (volumeDb: number): number => Math.pow(10, volumeDb / 20);

/**
 * Absolute-timeline audio mixer kept outside overlapping visual transitions.
 * Wires dialogue clips, continuous looping room tone, and micro-SFX from timeline.json.
 */
export const AudioTrack: React.FC<AudioTrackProps> = ({ timeline }) => {
  const roomToneFile = timeline.roomTone?.audioFile || timeline.roomTone?.file || null;
  const roomToneGain =
    timeline.roomTone && Number.isFinite(timeline.roomTone.volumeDb)
      ? dbToGain(timeline.roomTone.volumeDb)
      : dbToGain(-22);

  return (
    <>
      {roomToneFile ? (
        <Sequence from={0} durationInFrames={Math.max(1, timeline.totalFrames)}>
          <Audio
            src={staticFile(roomToneFile)}
            volume={roomToneGain}
            loop={timeline.roomTone?.loop ?? true}
          />
        </Sequence>
      ) : null}

      {timeline.lines.map((line) => {
        if (!line.audioFile) {
          return null;
        }
        const duration = Math.max(1, line.speechEndFrame - line.speechStartFrame + 15);
        return (
          <Sequence
            key={`voice-${line.id}`}
            from={Math.max(0, line.speechStartFrame)}
            durationInFrames={duration}
          >
            <Audio src={staticFile(line.audioFile)} volume={1.0} />
          </Sequence>
        );
      })}

      {timeline.sfxEvents.map((evt, idx) => {
        const sfxFile = evt.audioFile || evt.file;
        if (!sfxFile) {
          return null;
        }
        const gain = Number.isFinite(evt.volumeDb) ? dbToGain(evt.volumeDb) : dbToGain(-18);
        return (
          <Sequence
            key={`sfx-${evt.id}-${evt.startFrame}-${idx}`}
            from={Math.max(0, evt.startFrame)}
          >
            <Audio src={staticFile(sfxFile)} volume={gain} />
          </Sequence>
        );
      })}
    </>
  );
};
