import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatPrice(price: number): string {
  if (price === 0) return "Free";
  return new Intl.NumberFormat("fr-TN", {
    style: "currency",
    currency: "TND",
    minimumFractionDigits: 3,
    maximumFractionDigits: 3,
  }).format(price);
}

export function formatNumber(n: number): string {
  if (n >= 1_000_000) return `${(n / 1_000_000).toFixed(1)}M`;
  if (n >= 1_000) return `${(n / 1_000).toFixed(1)}K`;
  return n.toString();
}

export function formatDate(date: string): string {
  return new Intl.DateTimeFormat("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
  }).format(new Date(date));
}

export function getCategoryColor(category: string): string {
  const map: Record<string, string> = {
    nlp: "bg-blue-500/20 text-blue-300 border-blue-500/30",
    vision: "bg-purple-500/20 text-purple-300 border-purple-500/30",
    audio: "bg-green-500/20 text-green-300 border-green-500/30",
    multimodal: "bg-pink-500/20 text-pink-300 border-pink-500/30",
    code: "bg-amber-500/20 text-amber-300 border-amber-500/30",
    data: "bg-cyan-500/20 text-cyan-300 border-cyan-500/30",
    other: "bg-gray-500/20 text-gray-300 border-gray-500/30",
  };
  return map[category] ?? map.other;
}

export function getCategoryIcon(category: string): string {
  const map: Record<string, string> = {
    nlp: "💬",
    vision: "👁️",
    audio: "🎵",
    multimodal: "🔮",
    code: "💻",
    data: "📊",
    other: "🤖",
  };
  return map[category] ?? "🤖";
}
