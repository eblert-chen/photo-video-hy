"use client";

import type { Task } from "@/types";
import { Play, Image as ImageIcon } from "lucide-react";

interface Props {
  items: Task[];
  onItemClick: (task: Task) => void;
}

const API_STATIC =
  process.env.NEXT_PUBLIC_API_URL?.replace("/api", "") ||
  "http://localhost:8001";

export function MediaGrid({ items, onItemClick }: Props) {
  if (items.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-muted-foreground">
        <ImageIcon size={48} className="mb-3 opacity-40" />
        <p>暂无生成作品</p>
        <p className="text-sm">前往创作工作台开始生成</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2 gap-4 md:grid-cols-3 lg:grid-cols-4">
      {items.map((task) => (
        <button
          key={task.task_id}
          onClick={() => onItemClick(task)}
          className="group relative aspect-square overflow-hidden rounded-lg border border-border bg-card transition-colors hover:border-primary/50"
        >
          {task.task_type === "image" ? (
            <img
              src={`${API_STATIC}${task.result_url}`}
              alt="Generated"
              className="h-full w-full object-cover"
              loading="lazy"
            />
          ) : (
            <div className="flex h-full w-full items-center justify-center bg-muted">
              <Play
                size={48}
                className="text-muted-foreground transition-transform group-hover:scale-110"
              />
              <div className="absolute inset-0 bg-black/0 transition-colors group-hover:bg-black/20" />
            </div>
          )}

          <div className="absolute bottom-0 left-0 right-0 bg-gradient-to-t from-black/60 to-transparent p-2 opacity-0 transition-opacity group-hover:opacity-100">
            <p className="truncate text-left text-xs text-white">
              点击查看
            </p>
          </div>
        </button>
      ))}
    </div>
  );
}
