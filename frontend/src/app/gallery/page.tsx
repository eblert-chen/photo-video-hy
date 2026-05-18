"use client";

import { useCallback, useEffect, useState } from "react";
import { api } from "@/lib/api";
import { MediaGrid } from "@/components/gallery/MediaGrid";
import { VideoPlayer } from "@/components/gallery/VideoPlayer";
import type { Task } from "@/types";
import { Loader2 } from "lucide-react";

export default function GalleryPage() {
  const [tab, setTab] = useState<"image" | "video">("image");
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedVideo, setSelectedVideo] = useState<string | null>(null);

  const fetchTasks = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.get<{
        items: Task[];
      }>(`/tasks/?task_type=${tab}&status=completed&limit=50`);
      setTasks(data.items);
    } catch (err) {
      console.error("Failed to load gallery:", err);
    } finally {
      setLoading(false);
    }
  }, [tab]);

  useEffect(() => {
    fetchTasks();
  }, [fetchTasks]);

  return (
    <div className="p-6">
      <h2 className="mb-4 text-lg font-semibold">画廊</h2>

      <div className="mb-4 flex gap-2">
        <button
          onClick={() => setTab("image")}
          className={`rounded-md px-4 py-1.5 text-sm transition-colors ${
            tab === "image"
              ? "bg-primary text-primary-foreground"
              : "bg-secondary text-muted-foreground hover:bg-accent"
          }`}
        >
          图像
        </button>
        <button
          onClick={() => setTab("video")}
          className={`rounded-md px-4 py-1.5 text-sm transition-colors ${
            tab === "video"
              ? "bg-primary text-primary-foreground"
              : "bg-secondary text-muted-foreground hover:bg-accent"
          }`}
        >
          视频
        </button>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </div>
      ) : (
        <MediaGrid
          items={tasks}
          onItemClick={(task) => {
            if (task.task_type === "video" && task.result_url) {
              setSelectedVideo(task.result_url);
            }
          }}
        />
      )}

      {selectedVideo && (
        <VideoPlayer
          src={`${process.env.NEXT_PUBLIC_API_URL?.replace("/api", "") || "http://localhost:8001"}${selectedVideo}`}
          onClose={() => setSelectedVideo(null)}
        />
      )}
    </div>
  );
}
