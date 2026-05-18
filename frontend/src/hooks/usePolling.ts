"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { Task } from "@/types";

interface UsePollingReturn {
  task: Task | null;
  isLoading: boolean;
  error: string | null;
  startPolling: (taskId: string) => void;
  stopPolling: () => void;
}

export function usePolling(interval: number = 4000): UsePollingReturn {
  const [task, setTask] = useState<Task | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const taskIdRef = useRef<string | null>(null);

  const stopPolling = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
    setIsLoading(false);
  }, []);

  const poll = useCallback(async (taskId: string) => {
    try {
      const t = await api.get<Task>(`/tasks/${taskId}`);
      setTask(t);
      setError(null);
      if (t.status === "completed" || t.status === "failed") {
        stopPolling();
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Polling error");
      stopPolling();
    }
  }, [stopPolling]);

  const startPolling = useCallback(
    (taskId: string) => {
      stopPolling();
      taskIdRef.current = taskId;
      setIsLoading(true);
      setTask(null);
      setError(null);
      poll(taskId);
      intervalRef.current = setInterval(() => poll(taskId), interval);
    },
    [interval, poll, stopPolling]
  );

  useEffect(() => {
    return () => stopPolling();
  }, [stopPolling]);

  return { task, isLoading, error, startPolling, stopPolling };
}
