"use client";

import { useCallback, useRef, useState } from "react";
import { api } from "@/lib/api";
import type { SSEChunk } from "@/types";

interface UseSSEReturn {
  isStreaming: boolean;
  startStream: (
    path: string,
    body: object,
    onToken: (token: string) => void,
    onComplete: (fullText: string, chatId: string) => void,
    onError: (err: Error) => void
  ) => Promise<void>;
  stopStream: () => void;
}

export function useSSE(): UseSSEReturn {
  const [isStreaming, setIsStreaming] = useState(false);
  const abortRef = useRef<AbortController | null>(null);

  const startStream = useCallback(
    async (
      path: string,
      body: object,
      onToken: (token: string) => void,
      onComplete: (fullText: string, chatId: string) => void,
      onError: (err: Error) => void
    ) => {
      setIsStreaming(true);
      abortRef.current = new AbortController();

      const token = localStorage.getItem("access_token");
      if (!token) {
        onError(new Error("Not authenticated"));
        setIsStreaming(false);
        return;
      }

      const fullTextParts: string[] = [];
      let chatId = "";

      try {
        const res = await fetch(
          `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8001/api"}${path}`,
          {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              Authorization: `Bearer ${token}`,
            },
            body: JSON.stringify(body),
            signal: abortRef.current.signal,
          }
        );

        if (!res.ok) {
          const errData = await res.json().catch(() => ({}));
          throw new Error(errData.detail || `Stream error: ${res.status}`);
        }

        const reader = res.body!.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() || "";

          for (const line of lines) {
            if (!line.startsWith("data: ")) continue;
            const jsonStr = line.slice(6);
            try {
              const data: SSEChunk = JSON.parse(jsonStr);
              if (data.error) {
                onError(new Error(data.error));
                return;
              }
              if (data.done) {
                chatId = data.chat_id || "";
                onComplete(fullTextParts.join(""), chatId);
                return;
              }
              if (data.delta) {
                fullTextParts.push(data.delta);
                onToken(data.delta);
              }
            } catch {
              // skip malformed JSON lines
            }
          }
        }
        onComplete(fullTextParts.join(""), chatId);
      } catch (err: unknown) {
        if (err instanceof Error && err.name !== "AbortError") {
          onError(err);
        }
      } finally {
        setIsStreaming(false);
      }
    },
    []
  );

  const stopStream = useCallback(() => {
    abortRef.current?.abort();
    setIsStreaming(false);
  }, []);

  return { isStreaming, startStream, stopStream };
}
