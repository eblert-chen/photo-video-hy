"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { useSSE } from "@/hooks/useSSE";
import { ChatPanel } from "@/components/chat/ChatPanel";
import type { ChatListItem, ChatMessage } from "@/types";
import { Plus, Send, Square } from "lucide-react";
import { toast } from "sonner";

export default function ChatPage() {
  const [chats, setChats] = useState<ChatListItem[]>([]);
  const [currentChatId, setCurrentChatId] = useState<string | null>(null);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [streamingText, setStreamingText] = useState("");
  const { isStreaming, startStream, stopStream } = useSSE();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.get<ChatListItem[]>("/chat/").then(setChats).catch(console.error);
  }, []);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingText, scrollToBottom]);

  async function loadChat(chatId: string) {
    try {
      const chat = await api.get<{ messages: ChatMessage[] }>(`/chat/${chatId}`);
      setCurrentChatId(chatId);
      setMessages(chat.messages || []);
    } catch {
      toast.error("加载聊天失败");
    }
  }

  async function handleNewChat() {
    setCurrentChatId(null);
    setMessages([]);
    setStreamingText("");
  }

  async function handleSend() {
    if (!input.trim() || isStreaming) return;

    const userMessage: ChatMessage = {
      role: "user",
      content: input.trim(),
      timestamp: new Date().toISOString(),
    };

    const updatedMessages = [...messages, userMessage];
    setMessages(updatedMessages);
    setInput("");

    await startStream(
      "/chat/stream",
      {
        chat_id: currentChatId,
        message: userMessage.content,
      },
      (token) => {
        setStreamingText((prev) => prev + token);
      },
      (fullText, chatId) => {
        if (chatId && !currentChatId) {
          setCurrentChatId(chatId);
          api.get<ChatListItem[]>("/chat/").then(setChats).catch(console.error);
        }
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            content: fullText,
            timestamp: new Date().toISOString(),
          },
        ]);
        setStreamingText("");
      },
      (err) => {
        toast.error(err.message);
        setStreamingText("");
      }
    );
  }

  return (
    <div className="flex h-full">
      <div className="w-64 border-r border-border bg-card p-3">
        <button
          onClick={handleNewChat}
          className="mb-3 flex w-full items-center gap-2 rounded-md border border-border px-3 py-2 text-sm transition-colors hover:bg-accent"
        >
          <Plus size={16} />
          新对话
        </button>

        <div className="space-y-1">
          {chats.map((chat) => (
            <button
              key={chat.id}
              onClick={() => loadChat(chat.id)}
              className={`w-full rounded-md px-3 py-2 text-left text-sm transition-colors hover:bg-accent ${
                chat.id === currentChatId
                  ? "bg-accent text-foreground"
                  : "text-muted-foreground"
              }`}
            >
              <p className="truncate">{chat.title}</p>
              <p className="text-xs text-muted-foreground">
                {chat.message_count} 条消息
              </p>
            </button>
          ))}
        </div>
      </div>

      <div className="flex flex-1 flex-col">
        <ChatPanel
          messages={messages}
          streamingText={isStreaming ? streamingText : undefined}
        />
        <div ref={messagesEndRef} />

        <div className="border-t border-border p-4">
          <div className="flex items-center gap-2">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                  e.preventDefault();
                  handleSend();
                }
              }}
              placeholder="输入消息..."
              disabled={isStreaming}
              className="flex-1 rounded-md border border-border bg-background px-4 py-2 text-sm outline-none focus:border-primary disabled:opacity-50"
            />
            {isStreaming ? (
              <button
                onClick={stopStream}
                className="rounded-md bg-red-500 p-2 text-white transition-opacity hover:opacity-90"
              >
                <Square size={16} fill="currentColor" />
              </button>
            ) : (
              <button
                onClick={handleSend}
                disabled={!input.trim()}
                className="rounded-md bg-primary p-2 text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-50"
              >
                <Send size={16} />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
