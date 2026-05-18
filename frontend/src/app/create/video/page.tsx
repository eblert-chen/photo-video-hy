"use client";

import { useState } from "react";
import { api } from "@/lib/api";
import { usePolling } from "@/hooks/usePolling";
import { ParameterForm } from "@/components/create/ParameterForm";
import { statusLabel } from "@/lib/utils";
import { Loader2, Download } from "lucide-react";

export default function VideoCreatePage() {
  const [submitting, setSubmitting] = useState(false);
  const { task, isLoading, error, startPolling } = usePolling(5000);

  async function handleSubmit(params: Record<string, unknown>) {
    setSubmitting(true);
    try {
      const result = await api.post<{ task_id: string }>("/tasks/video", {
        prompt: params.prompt,
        negative_prompt: params.negative_prompt || "",
        num_frames: params.num_frames,
        fps: params.fps,
        num_inference_steps: params.steps,
        seed: params.seed || null,
        guidance_scale: params.guidance_scale,
      });
      startPolling(result.task_id);
    } catch (err: unknown) {
      alert(err instanceof Error ? err.message : "Request failed");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="flex h-full gap-6 p-6">
      <div className="w-80 shrink-0">
        <h2 className="mb-4 text-lg font-semibold">视频生成</h2>
        <ParameterForm
          taskType="video"
          onSubmit={handleSubmit}
          isSubmitting={submitting || isLoading}
        />
      </div>

      <div className="flex flex-1 items-center justify-center rounded-lg border border-border bg-card">
        {!task && !isLoading && (
          <div className="text-center text-muted-foreground">
            <p className="text-lg">输入参数并点击生成</p>
            <p className="text-sm">使用 AI 模型创建视频</p>
          </div>
        )}

        {(isLoading || submitting) && (
          <div className="text-center">
            <Loader2 className="mx-auto mb-2 h-8 w-8 animate-spin text-primary" />
            <p className="text-sm text-muted-foreground">
              {task ? statusLabel(task.status) : "提交中..."}
            </p>
            {task && (
              <div className="mt-3 w-64">
                <div className="mb-1 flex justify-between text-xs text-muted-foreground">
                  <span>{statusLabel(task.status)}</span>
                  <span>{Math.round(task.progress * 100)}%</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-muted">
                  <div
                    className="h-full rounded-full bg-primary transition-all duration-500"
                    style={{ width: `${task.progress * 100}%` }}
                  />
                </div>
              </div>
            )}
          </div>
        )}

        {task?.status === "completed" && task.result_url && (
          <div className="p-4 text-center">
            <video
              controls
              className="max-h-[60vh] max-w-full rounded-lg"
              src={`${process.env.NEXT_PUBLIC_API_URL?.replace("/api", "") || "http://localhost:8001"}${task.result_url}`}
            />
            <a
              href={`${process.env.NEXT_PUBLIC_API_URL?.replace("/api", "") || "http://localhost:8001"}${task.result_url}`}
              download
              className="mt-3 inline-flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-sm text-primary-foreground hover:opacity-90"
            >
              <Download size={16} />
              下载视频
            </a>
          </div>
        )}

        {task?.status === "failed" && (
          <div className="text-center text-red-400">
            <p>生成失败</p>
            <p className="text-sm">{task.error_message}</p>
          </div>
        )}
      </div>
    </div>
  );
}
