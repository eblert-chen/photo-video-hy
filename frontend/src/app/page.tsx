"use client";

import { useRouter } from "next/navigation";
import { MessageSquare, Image, Video, FolderOpen } from "lucide-react";

const cards = [
  {
    title: "AI 聊天",
    desc: "与 AI 对话，获取创意灵感",
    href: "/chat",
    icon: MessageSquare,
    color: "text-blue-400",
    bg: "bg-blue-400/10",
  },
  {
    title: "图像生成",
    desc: "使用 AI 生成高质量图像",
    href: "/create/image",
    icon: Image,
    color: "text-purple-400",
    bg: "bg-purple-400/10",
  },
  {
    title: "视频生成",
    desc: "使用 AI 创建视频",
    href: "/create/video",
    icon: Video,
    color: "text-pink-400",
    bg: "bg-pink-400/10",
  },
  {
    title: "画廊",
    desc: "浏览和管理生成的作品",
    href: "/gallery",
    icon: FolderOpen,
    color: "text-green-400",
    bg: "bg-green-400/10",
  },
];

export default function DashboardPage() {
  const router = useRouter();

  return (
    <div className="p-8">
      <div className="mb-8">
        <h2 className="text-2xl font-bold">仪表盘</h2>
        <p className="mt-1 text-muted-foreground">欢迎使用华阳 AI 创作平台</p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
        {cards.map((card) => {
          const Icon = card.icon;
          return (
            <button
              key={card.href}
              onClick={() => router.push(card.href)}
              className="flex items-start gap-4 rounded-lg border border-border bg-card p-6 text-left transition-colors hover:border-primary/50 hover:bg-accent"
            >
              <div className={`rounded-lg p-3 ${card.bg}`}>
                <Icon className={`h-6 w-6 ${card.color}`} />
              </div>
              <div>
                <h3 className="font-semibold">{card.title}</h3>
                <p className="mt-1 text-sm text-muted-foreground">
                  {card.desc}
                </p>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
}
