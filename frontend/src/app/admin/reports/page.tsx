"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Flag, CheckCircle2, Eye,
} from "lucide-react";
import api from "@/lib/api";
import { Report } from "@/types";
import { formatDate, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

export default function AdminReportsPage() {
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const [resolveModal, setResolveModal] = useState<Report | null>(null);
  const [resolveNote, setResolveNote] = useState("");

  useEffect(() => { fetchReports(); }, []);

  const fetchReports = async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/reports");
      setReports(data);
    } catch { } finally { setLoading(false); }
  };

  const resolve = async (reportId: string, status: string) => {
    try {
      await api.patch(`/admin/reports/${reportId}`, { status, admin_note: resolveNote || undefined });
      toast("Report updated", "success");
      setReports((r) => r.map((x) => (x.id === reportId ? { ...x, status: status as any, admin_note: resolveNote } : x)));
      setResolveModal(null);
      setResolveNote("");
    } catch { toast("Error updating report", "error"); }
  };

  const filtered = filter === "all" ? reports : reports.filter((r) => r.status === filter);
  const pendingCount = reports.filter((r) => r.status === "pending").length;

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        {[1, 2, 3].map((i) => <div key={i} className="h-24 bg-white/5 rounded-xl animate-pulse" />)}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Reports & Moderation</h1>
        <p className="text-white/40 text-sm mt-1">Review and manage user-submitted reports</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Total Reports", value: reports.length, color: "text-white" },
          { label: "Pending", value: pendingCount, color: "text-amber-400" },
          { label: "Resolved", value: reports.filter((r) => r.status === "resolved").length, color: "text-emerald-400" },
          { label: "Dismissed", value: reports.filter((r) => r.status === "dismissed").length, color: "text-white/40" },
        ].map((s) => (
          <div key={s.label} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
            <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
            <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-5 gap-4">
          <h2 className="text-white font-semibold text-lg flex items-center gap-2">
            <Flag className="w-5 h-5 text-red-400" />
            Reports ({filtered.length})
          </h2>
          <div className="flex gap-1 p-0.5 rounded-lg bg-white/5 border border-white/[0.08] overflow-x-auto">
            {["all", "pending", "reviewed", "resolved", "dismissed"].map((f) => (
              <button key={f} onClick={() => setFilter(f)}
                className={cn(
                  "px-3 py-1.5 rounded-md text-xs font-medium transition-all capitalize whitespace-nowrap",
                  filter === f ? "bg-brand-600 text-white" : "text-white/40 hover:text-white"
                )}>
                {f}
              </button>
            ))}
          </div>
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12">
            <CheckCircle2 className="w-14 h-14 text-emerald-400/30 mx-auto mb-3" />
            <p className="text-white/40 text-lg">No reports to show</p>
            <p className="text-white/20 text-sm mt-1">The platform is running smoothly</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filtered.map((r) => (
              <div key={r.id} className={cn(
                "p-4 rounded-xl border transition-all",
                r.status === "pending" ? "bg-red-500/5 border-red-500/15" :
                r.status === "resolved" ? "bg-emerald-500/5 border-emerald-500/15" :
                "bg-white/[0.02] border-white/[0.04]"
              )}>
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1 flex-wrap">
                      <span className={cn(
                        "px-2 py-0.5 rounded-full text-[10px] font-bold uppercase",
                        r.reason === "spam" ? "bg-amber-500/20 text-amber-400" :
                        r.reason === "malware" ? "bg-red-500/20 text-red-400" :
                        r.reason === "copyright" ? "bg-purple-500/20 text-purple-400" :
                        "bg-white/10 text-white/50"
                      )}>{r.reason}</span>
                      <span className={cn(
                        "px-2 py-0.5 rounded-full text-[10px] font-bold",
                        r.status === "pending" ? "bg-amber-500/20 text-amber-400" :
                        r.status === "resolved" ? "bg-emerald-500/20 text-emerald-400" :
                        r.status === "dismissed" ? "bg-white/10 text-white/40" :
                        "bg-blue-500/20 text-blue-400"
                      )}>{r.status}</span>
                    </div>
                    <p className="text-white/60 text-sm mt-1">{r.description || "No description provided"}</p>
                    <div className="flex items-center gap-3 mt-2 text-xs text-white/25 flex-wrap">
                      <span>Reporter: {r.reporter_name || r.reporter_id?.substring(0, 8)}</span>
                      {(r.model_name || r.model_id) && <span>Model: {r.model_name || r.model_id?.substring(0, 8)}</span>}
                      {(r.reported_user_name || r.reported_user_id) && <span>User: {r.reported_user_name || r.reported_user_id?.substring(0, 8)}</span>}
                      <span>Filed: {formatDate(r.created_at)}</span>
                    </div>
                    {r.admin_note && (
                      <div className="mt-2 p-2 rounded-lg bg-white/5 text-xs text-white/40">
                        <span className="text-white/60 font-medium">Admin note:</span> {r.admin_note}
                      </div>
                    )}
                  </div>
                  {r.status === "pending" && (
                    <button
                      onClick={() => { setResolveModal(r); setResolveNote(""); }}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-brand-500/10 border border-brand-500/20 text-brand-400 hover:bg-brand-500/20 text-sm transition-all flex-shrink-0"
                    >
                      <Eye className="w-4 h-4" /> Review
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Resolve Modal */}
      <AnimatePresence>
        {resolveModal && (
          <motion.div
            initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4"
            onClick={() => setResolveModal(null)}
          >
            <motion.div
              initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }}
              className="bg-[#0e0e1c] border border-white/10 rounded-2xl p-6 max-w-md w-full shadow-2xl"
              onClick={(e: React.MouseEvent) => e.stopPropagation()}
            >
              <h3 className="text-white font-semibold text-lg mb-4">Resolve Report</h3>
              <div className="mb-4">
                <p className="text-white/40 text-sm mb-1">Reason: <span className="text-white/70 uppercase">{resolveModal.reason}</span></p>
                <p className="text-white/40 text-sm">{resolveModal.description || "No description"}</p>
              </div>
              <div className="mb-4">
                <label className="block text-sm text-white/60 mb-2">Admin Note (optional)</label>
                <textarea
                  value={resolveNote}
                  onChange={(e) => setResolveNote(e.target.value)}
                  placeholder="Add a note about your decision..."
                  rows={3}
                  className="input resize-none text-sm"
                />
              </div>
              <div className="flex gap-2">
                <button onClick={() => resolve(resolveModal.id, "dismissed")}
                  className="flex-1 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white/60 hover:text-white text-sm font-medium transition-all">
                  Dismiss
                </button>
                <button onClick={() => resolve(resolveModal.id, "resolved")}
                  className="flex-1 py-2.5 rounded-xl bg-emerald-500/15 border border-emerald-500/25 text-emerald-400 hover:bg-emerald-500/25 text-sm font-medium transition-all">
                  Resolve
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
