export interface User {
  id: string;
  username: string;
  email?: string;
  created_at: string;
}

export interface AuthTokens {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
}

export interface Chat {
  id: string;
  title: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
}

export interface ChatListItem {
  id: string;
  title: string;
  message_count: number;
  created_at: string;
  updated_at: string;
}

export type TaskType = "image" | "video";
export type TaskStatus = "queued" | "running" | "completed" | "failed";

export interface ImageParams {
  prompt: string;
  negative_prompt?: string;
  width: number;
  height: number;
  steps: number;
  seed?: number;
  guidance_scale: number;
}

export interface VideoParams {
  prompt: string;
  negative_prompt?: string;
  num_frames: number;
  fps: number;
  steps: number;
  seed?: number;
  guidance_scale: number;
}

export interface Task {
  task_id: string;
  task_type: TaskType;
  status: TaskStatus;
  progress: number;
  result_url?: string;
  error_message?: string;
  created_at: string;
  completed_at?: string;
}

export interface TaskListResponse {
  items: Task[];
  total: number;
  skip: number;
  limit: number;
}

export interface SSEChunk {
  delta: string;
  done: boolean;
  chat_id?: string;
  error?: string;
}
