"use client";

import { X, Download } from "lucide-react";

interface Props {
  src: string;
  onClose: () => void;
}

export function VideoPlayer({ src, onClose }: Props) {
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 p-8"
      onClick={onClose}
    >
      <div
        className="relative max-h-full max-w-full"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="absolute -top-10 right-0 flex gap-2">
          <a
            href={src}
            download
            className="flex items-center gap-1 rounded bg-white/10 px-3 py-1 text-sm text-white transition-colors hover:bg-white/20"
          >
            <Download size={14} />
            下载
          </a>
          <button
            onClick={onClose}
            className="rounded bg-white/10 p-1 text-white transition-colors hover:bg-white/20"
          >
            <X size={18} />
          </button>
        </div>

        <video
          controls
          autoPlay
          className="max-h-[80vh] max-w-[90vw] rounded-lg"
          src={src}
        />
      </div>
    </div>
  );
}
