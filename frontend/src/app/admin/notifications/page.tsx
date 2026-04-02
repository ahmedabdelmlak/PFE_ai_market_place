"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Bell, Send, Users, Megaphone } from "lucide-react";
import api from "@/lib/api";
import { toast } from "@/components/ui/Toaster";
import { cn } from "@/lib/utils";

export default function AdminNotificationsPage() {
  const [title, setTitle] = useState("");
  const [message, setMessage] = useState("");
  const [sending, setSending] = useState(false);
  const [history, setHistory] = useState<{ title: string; message: string; date: string }[]>([]);

  const broadcast = async () => {
    if (!title.trim() || !message.trim()) {
      toast("Title and message are required", "error");
      return;
    }
    setSending(true);
    try {
      await api.post("/admin/notifications/broadcast", { title: title.trim(), message: message.trim() });
      toast("Notification sent to all users!", "success");
      setHistory((h) => [{ title: title.trim(), message: message.trim(), date: new Date().toLocaleString() }, ...h]);
      setTitle("");
      setMessage("");
    } catch {
      toast("Failed to send notification", "error");
    } finally {
      setSending(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Notifications</h1>
        <p className="text-white/40 text-sm mt-1">Broadcast announcements to all platform users</p>
      </div>

      <div className="grid lg:grid-cols-2 gap-6">
        {/* Compose */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Megaphone className="w-5 h-5 text-brand-400" />
            Compose Broadcast
          </h2>

          <div className="space-y-4">
            <div>
              <label className="block text-sm text-white/60 mb-1.5">Title</label>
              <input
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. Scheduled Maintenance"
                className="input text-sm"
                maxLength={120}
              />
            </div>
            <div>
              <label className="block text-sm text-white/60 mb-1.5">Message</label>
              <textarea
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                placeholder="Write your announcement..."
                rows={5}
                className="input resize-none text-sm"
                maxLength={1000}
              />
              <p className="text-white/20 text-xs mt-1 text-right">{message.length}/1000</p>
            </div>

            {/* Preview */}
            {(title || message) && (
              <motion.div
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                className="p-4 rounded-xl bg-brand-500/5 border border-brand-500/15"
              >
                <p className="text-xs text-brand-400 font-medium mb-1">Preview</p>
                <p className="text-white text-sm font-medium">{title || "Untitled"}</p>
                <p className="text-white/50 text-sm mt-0.5">{message || "No message"}</p>
              </motion.div>
            )}

            <button
              onClick={broadcast}
              disabled={sending || !title.trim() || !message.trim()}
              className={cn(
                "w-full py-3 rounded-xl font-semibold text-sm flex items-center justify-center gap-2 transition-all",
                sending || !title.trim() || !message.trim()
                  ? "bg-white/5 text-white/20 cursor-not-allowed"
                  : "bg-gradient-to-r from-brand-600 to-brand-500 text-white hover:shadow-lg hover:shadow-brand-500/20"
              )}
            >
              {sending ? (
                <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
              {sending ? "Sending..." : "Send to All Users"}
            </button>
          </div>
        </div>

        {/* Session History */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Bell className="w-5 h-5 text-amber-400" />
            Sent This Session
          </h2>

          {history.length === 0 ? (
            <div className="text-center py-12">
              <Users className="w-12 h-12 text-white/10 mx-auto mb-3" />
              <p className="text-white/30 text-sm">No broadcasts sent yet</p>
              <p className="text-white/15 text-xs mt-1">Compose a message to get started</p>
            </div>
          ) : (
            <div className="space-y-3">
              {history.map((h, i) => (
                <div key={i} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.06]">
                  <div className="flex items-center justify-between">
                    <p className="text-white text-sm font-medium">{h.title}</p>
                    <span className="text-white/20 text-xs">{h.date}</span>
                  </div>
                  <p className="text-white/40 text-xs mt-1 line-clamp-2">{h.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
