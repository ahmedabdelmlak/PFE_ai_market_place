"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  Bell,
  Info,
  Loader2,
  CheckCircle2,
  XCircle,
  ArrowLeft,
} from "lucide-react";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import type { Notification } from "@/types";
import { cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

const NOTIF_ICONS: Record<string, JSX.Element> = {
  upload_testing: <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />,
  upload_passed: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  upload_failed: <XCircle className="w-4 h-4 text-red-400" />,
  model_approved: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  model_rejected: <XCircle className="w-4 h-4 text-red-400" />,
  info: <Info className="w-4 h-4 text-brand-400" />,
};

export default function NotificationsPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFromStorage();
  }, [loadFromStorage]);

  useEffect(() => {
    if (user === null) return;
    if (!user) {
      router.push("/auth/login");
      return;
    }

    const fetchNotifications = async () => {
      setLoading(true);
      try {
        const { data } = await api.get("/notifications");
        setNotifications(data);
      } catch {
        toast("Could not load notifications", "error");
      } finally {
        setLoading(false);
      }
    };

    fetchNotifications();
  }, [user, router]);

  const markOneRead = async (id: string) => {
    try {
      await api.patch(`/notifications/${id}/read`);
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)));
    } catch {}
  };

  const markAllRead = async () => {
    try {
      await api.patch("/notifications/read-all");
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      toast("All notifications marked as read", "success");
    } catch {
      toast("Could not mark notifications as read", "error");
    }
  };

  const unread = notifications.filter((n) => !n.is_read).length;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-5xl mx-auto px-4 sm:px-6">
        <div className="mb-6 flex items-center justify-between gap-4">
          <div>
            <Link
              href="/dashboard"
              className="inline-flex items-center gap-1.5 text-white/40 hover:text-white/70 text-xs mb-3 transition-colors"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              Back to dashboard
            </Link>
            <h1 className="text-3xl font-bold text-white flex items-center gap-2">
              <Bell className="w-6 h-6 text-brand-400" />
              Notifications
            </h1>
            <p className="text-white/40 mt-1 text-sm">
              All account notifications with their date and time.
            </p>
          </div>

          <div className="text-right">
            <p className="text-xs text-white/30">Unread</p>
            <p className="text-xl font-semibold text-brand-300">{unread}</p>
            {unread > 0 && (
              <button
                onClick={markAllRead}
                className="mt-2 text-xs px-3 py-1.5 rounded-lg border border-brand-500/30 bg-brand-500/10 text-brand-300 hover:bg-brand-500/15 transition-all"
              >
                Mark all read
              </button>
            )}
          </div>
        </div>

        <div className="glass-card overflow-hidden">
          {loading ? (
            <div className="py-14 text-center">
              <Loader2 className="w-8 h-8 text-brand-400 animate-spin mx-auto mb-2" />
              <p className="text-white/40 text-sm">Loading notifications...</p>
            </div>
          ) : notifications.length === 0 ? (
            <div className="py-14 text-center">
              <Bell className="w-8 h-8 text-white/15 mx-auto mb-2" />
              <p className="text-white/40">No notifications yet</p>
            </div>
          ) : (
            <div>
              {notifications.map((n, idx) => (
                <motion.div
                  key={n.id}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: idx * 0.02 }}
                  className={cn(
                    "px-5 py-4 border-b border-white/5",
                    !n.is_read && "bg-brand-500/5"
                  )}
                >
                  <div className="flex items-start gap-3">
                    <div className="mt-0.5 flex-shrink-0">{NOTIF_ICONS[n.type] || NOTIF_ICONS.info}</div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between gap-3">
                        <p className={cn("font-medium", n.is_read ? "text-white/70" : "text-white")}>{n.title}</p>
                        {!n.is_read && <span className="w-2 h-2 rounded-full bg-brand-500 flex-shrink-0" />}
                      </div>

                      <p className="text-white/45 text-sm mt-1 whitespace-pre-wrap">{n.message}</p>
                      <p className="text-white/25 text-xs mt-2">
                        {n.created_at ? new Date(n.created_at).toLocaleString() : ""}
                      </p>

                      <div className="mt-3 flex items-center gap-2">
                        {!n.is_read && (
                          <button
                            onClick={() => markOneRead(n.id)}
                            className="text-xs px-2.5 py-1 rounded-md border border-white/15 text-white/60 hover:text-white hover:border-white/25 transition-all"
                          >
                            Mark read
                          </button>
                        )}

                        {n.link && (
                          <Link
                            href={n.link}
                            className="text-xs px-2.5 py-1 rounded-md border border-brand-500/30 bg-brand-500/10 text-brand-300 hover:bg-brand-500/15 transition-all"
                          >
                            Open related page
                          </Link>
                        )}
                      </div>
                    </div>
                  </div>
                </motion.div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
