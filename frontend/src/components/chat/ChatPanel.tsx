"use client";

import { MessageBubble } from "./MessageBubble";
import type { ChatMessage } from "@/types";
import { MessageSquare } from "lucide-react";

interface Props {
  messages: ChatMessage[];
  streamingText?: string;
}

export function ChatPanel({ messages, streamingText }: Props) {
  if (messages.length === 0 && !streamingText) {
    return (
      <div className="flex flex-1 items-center justify-center text-muted-foreground">
        <div className="text-center">
          <MessageSquare size={48} className="mx-auto mb-4 opacity-40" />
          <p>开始一段新对话</p>
          <p className="text-sm">向 AI 发送消息，获取创意灵感</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 space-y-4 overflow-y-auto p-4">
      {messages.map((msg, i) => (
        <MessageBubble key={i} role={msg.role} content={msg.content} />
      ))}
      {streamingText && (
        <MessageBubble
          role="assistant"
          content={streamingText}
          isStreaming
        />
      )}
    </div>
  );
}
