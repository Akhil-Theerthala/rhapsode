export type CaptionMode = "burned_in" | "sidecar" | "off";

export interface TimelineCue {
  word: string;
  occurrence: number;
  visual: string;
  cueStartMs: number;
  cueStartLandMs: number;
  cueStartFrame: number;
  cueMs: number;
  cueLandMs: number;
  cueFrame: number;
  sfx?: string | null;
}

export interface TimelineLine {
  id: string;
  sceneId: string;
  chapter: string;
  text: string;
  ttsText: string;
  kind: "claim" | "narrative" | "analogy" | "boundary";
  role: string;
  delivery: string;
  visualBeat: string | null;
  onScreen: string;
  audioFile: string | null;
  anchors: string[];
  startMs: number;
  endMs: number;
  speechStartMs: number;
  speechEndMs: number;
  cueStartMs: number | null;
  cueStartLandMs: number | null;
  cueMs: number | null;
  cueLandMs: number | null;
  leadInMs: number;
  holdAfterMs: number;
  startFrame: number;
  endFrame: number;
  durationFrames: number;
  speechStartFrame: number;
  speechEndFrame: number;
  cueStartFrame: number | null;
  cueFrame: number | null;
  settledFrame: number;
  cues: TimelineCue[];
  sfx?: string | null;
}

export interface TimelineScene {
  id: string;
  title: string;
  chapter: string;
  purpose: string;
  startMs: number;
  endMs: number;
  startFrame: number;
  endFrame: number;
  durationFrames: number;
  lines: TimelineLine[];
}

export interface TimelineTransition {
  sceneId: string;
  kind: string;
  carrier: string | null;
  ms: number;
  audioOverlapMs: number;
  allowSpeechBridge: boolean;
  startMs: number;
  endMs: number;
  midpointMs: number;
  startFrame: number;
  endFrame: number;
  durationFrames: number;
  midpointFrame: number;
  audioBridgeStartMs: number;
  audioBridgeEndMs: number;
  sfx?: string | null;
}

export interface TimelineRoomTone {
  file: string | null;
  audioFile: string | null;
  volumeDb: number;
  loop: boolean;
}

export interface TimelineSfxEvent {
  id: string;
  file: string | null;
  audioFile: string | null;
  volumeDb: number;
  frame: number;
  startFrame: number;
  timing: "cue" | "anticipation" | "settle";
  source: string;
}

export interface Timeline {
  schemaVersion: number;
  version: number;
  slug: string;
  fps: number;
  width: number;
  height: number;
  totalFrames: number;
  durationMs: number;
  durationFrames: number;
  captionMode: CaptionMode;
  captionsFile: string | null;
  roomTone: TimelineRoomTone | null;
  meta: {
    slug: string;
    title: string;
    compositionId: string;
    depth: "low" | "medium" | "high";
    entry_profile: "novice" | "practitioner" | "advanced" | null;
    effort: "low" | "medium" | "high" | "ultra";
    fps: number;
    width: number;
    height: number;
    planningWpm: number;
  };
  presentation: {
    chrome: "none";
    captionsMode: "sidecar" | "burned";
    styleBrief?: string;
  };
  sfxEvents: TimelineSfxEvent[];
  sampleFrames: number[];
  boundaryFrames: number[][];
  scenes: TimelineScene[];
  transitions: TimelineTransition[];
  lines: TimelineLine[];
}

export interface CaptionCue {
  lineId: string;
  text: string;
  startMs: number;
  endMs: number;
  timestampMs: number;
  confidence: number | null;
}
