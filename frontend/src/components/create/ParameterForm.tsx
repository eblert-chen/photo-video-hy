"use client";

import { useState } from "react";
import type { TaskType } from "@/types";

interface Props {
  taskType: TaskType;
  onSubmit: (params: Record<string, unknown>) => void;
  isSubmitting: boolean;
}

const RESOLUTIONS = [
  { label: "512×512", width: 512, height: 512 },
  { label: "768×768", width: 768, height: 768 },
  { label: "1024×1024", width: 1024, height: 1024 },
  { label: "1024×576 (16:9)", width: 1024, height: 576 },
  { label: "576×1024 (9:16)", width: 576, height: 1024 },
];

const FRAME_OPTIONS = [16, 33, 49, 65, 81];

export function ParameterForm({ taskType, onSubmit, isSubmitting }: Props) {
  const [prompt, setPrompt] = useState("");
  const [negativePrompt, setNegativePrompt] = useState("");
  const [resolution, setResolution] = useState("1024×1024");
  const [numFrames, setNumFrames] = useState(81);
  const [fps, setFps] = useState(16);
  const [steps, setSteps] = useState(taskType === "video" ? 50 : 30);
  const [seed, setSeed] = useState("");
  const [guidanceScale, setGuidanceScale] = useState(7.5);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!prompt.trim()) return;

    const selectedRes =
      RESOLUTIONS.find((r) => r.label === resolution) || RESOLUTIONS[2];

    onSubmit({
      prompt: prompt.trim(),
      negative_prompt: negativePrompt.trim(),
      width: selectedRes.width,
      height: selectedRes.height,
      num_frames: numFrames,
      fps,
      steps,
      seed: seed ? parseInt(seed) : undefined,
      guidance_scale: guidanceScale,
    });
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="mb-1 block text-sm font-medium">Prompt</label>
        <textarea
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          placeholder="描述你想要生成的画面..."
          rows={3}
          className="w-full resize-none rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
          required
        />
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">负面提示词 (可选)</label>
        <input
          type="text"
          value={negativePrompt}
          onChange={(e) => setNegativePrompt(e.target.value)}
          placeholder="不想出现的内容..."
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
        />
      </div>

      {taskType === "image" ? (
        <div>
          <label className="mb-1 block text-sm font-medium">分辨率</label>
          <select
            value={resolution}
            onChange={(e) => setResolution(e.target.value)}
            className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
          >
            {RESOLUTIONS.map((r) => (
              <option key={r.label} value={r.label}>
                {r.label}
              </option>
            ))}
          </select>
        </div>
      ) : (
        <>
          <div>
            <label className="mb-1 block text-sm font-medium">
              帧数: {numFrames}
            </label>
            <input
              type="range"
              min={16}
              max={81}
              step={1}
              value={numFrames}
              onChange={(e) =>
                setNumFrames(
                  FRAME_OPTIONS.find(
                    (f) => f >= parseInt(e.target.value)
                  ) || 81
                )
              }
              className="w-full accent-primary"
            />
            <div className="flex justify-between text-xs text-muted-foreground">
              {FRAME_OPTIONS.map((f) => (
                <span
                  key={f}
                  className={`cursor-pointer ${numFrames === f ? "text-primary" : ""}`}
                  onClick={() => setNumFrames(f)}
                >
                  {f}
                </span>
              ))}
            </div>
          </div>

          <div>
            <label className="mb-1 block text-sm font-medium">
              FPS: {fps}
            </label>
            <input
              type="range"
              min={8}
              max={30}
              value={fps}
              onChange={(e) => setFps(parseInt(e.target.value))}
              className="w-full accent-primary"
            />
          </div>
        </>
      )}

      <div>
        <label className="mb-1 block text-sm font-medium">
          步数: {steps}
        </label>
        <input
          type="range"
          min={1}
          max={100}
          value={steps}
          onChange={(e) => setSteps(parseInt(e.target.value))}
          className="w-full accent-primary"
        />
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">
          Guidance: {guidanceScale}
        </label>
        <input
          type="range"
          min={1}
          max={20}
          step={0.5}
          value={guidanceScale}
          onChange={(e) => setGuidanceScale(parseFloat(e.target.value))}
          className="w-full accent-primary"
        />
      </div>

      <div>
        <label className="mb-1 block text-sm font-medium">Seed (可选)</label>
        <input
          type="number"
          value={seed}
          onChange={(e) => setSeed(e.target.value)}
          placeholder="留空为随机"
          className="w-full rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:border-primary"
        />
      </div>

      <button
        type="submit"
        disabled={isSubmitting || !prompt.trim()}
        className="w-full rounded-md bg-primary py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-50"
      >
        {isSubmitting ? "生成中..." : `生成${taskType === "image" ? "图片" : "视频"}`}
      </button>
    </form>
  );
}
