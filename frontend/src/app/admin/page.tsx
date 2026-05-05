"use client";

import { useEffect, useState, useCallback } from "react";
import { motion } from "framer-motion";
import {
  Users, Bot, DollarSign, Clock, Activity, Flag,
  ArrowUpRight, ArrowDownRight,
  BarChart3, TrendingUp, ShoppingBag, Key, Flame,
} from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import api from "@/lib/api";
import { AIModel, PlatformStats, User as UserType, Report, AdminPurchase } from "@/types";
import { formatPrice, formatNumber, formatDate, cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/components/ui/Toaster";

export default function AdminDashboard() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [stats, setStats] = useState<PlatformStats | null>(null);
  const [pendingModels, setPendingModels] = useState<AIModel[]>([]);
  const [allModels, setAllModels] = useState<AIModel[]>([]);
  const [allUsers, setAllUsers] = useState<UserType[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [purchases, setPurchases] = useState<AdminPurchase[]>([]);
  const [analytics, setAnalytics] = useState<Record<string, any> | null>(null);
  const [earnings, setEarnings] = useState<Record<string, any> | null>(null);
  const [queueStatus, setQueueStatus] = useState<Record<string, any> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFromStorage();
    const u = useAuthStore.getState().user;
    if (!u) { router.push("/auth/login"); return; }
    if (u.role !== "admin") { router.push("/"); return; }
    fetchAll();
  }, []);

  const fetchAll = useCallback(async () => {
    setLoading(true);
    try {
      const [statsRes, pendingRes, modelsRes, usersRes, reportsRes, purchasesRes, analyticsRes, earningsRes] = await Promise.all([
        api.get("/admin/stats"),
        api.get("/admin/models/pending"),
        api.get("/admin/models"),
        api.get("/admin/users"),
        api.get("/admin/reports").catch(() => ({ data: [] })),
        api.get("/admin/purchases").catch(() => ({ data: [] })),
        api.get("/admin/analytics").catch(() => ({ data: null })),
        api.get("/admin/earnings").catch(() => ({ data: null })),
      ]);
      setStats(statsRes.data);
      setPendingModels(pendingRes.data);
      setAllModels(modelsRes.data);
      setAllUsers(usersRes.data);
      setReports(reportsRes.data);
      setPurchases(purchasesRes.data);
      setAnalytics(analyticsRes.data);
      setEarnings(earningsRes.data);
      // Fetch queue status separately (non-blocking)
      api.get("/admin/queue/status").then(r => setQueueStatus(r.data)).catch(() => {});
    } catch (e: any) {
      console.error("Admin fetch failed:", e?.response?.status || e);
    } finally { setLoading(false); }
  }, []);

  const pendingReports = reports.filter((r) => r.status === "pending").length;
  const developerCount = allUsers.filter((u) => u.role === "developer").length;
  const approvedCount = allModels.filter((m) => m.status === "approved").length;

  if (loading) {
    return (
      <div className="space-y-6">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-32 bg-white/5 rounded-2xl animate-pulse" />
          ))}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="h-80 bg-white/5 rounded-2xl animate-pulse" />
          <div className="h-80 bg-white/5 rounded-2xl animate-pulse" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-white">Dashboard</h1>
        <p className="text-white/40 text-sm mt-1">Welcome back. Here&apos;s your platform overview.</p>
      </div>

      {/* Stat Cards */}
      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            { label: "Total Users", value: formatNumber(stats.total_users), icon: Users, color: "from-blue-500 to-blue-600", change: `${developerCount} devs`, up: true },
            { label: "AI Models", value: formatNumber(stats.total_models), icon: Bot, color: "from-purple-500 to-indigo-600", change: `${approvedCount} live`, up: true },
            { label: "Pending Review", value: String(stats.pending_models + pendingReports), icon: Clock, color: "from-amber-500 to-orange-600", change: `${stats.pending_models} models, ${pendingReports} reports`, up: false },
            { label: "Total Revenue", value: formatPrice(stats.total_revenue), icon: DollarSign, color: "from-emerald-500 to-teal-600", change: `${purchases.length} txns`, up: true },
          ].map((s, i) => (
            <motion.div
              key={s.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-5 hover:border-white/[0.12] transition-all"
            >
              <div className="flex items-start justify-between mb-4">
                <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${s.color} flex items-center justify-center`}>
                  <s.icon className="w-5 h-5 text-white" />
                </div>
                {s.up ? (
                  <ArrowUpRight className="w-4 h-4 text-emerald-400" />
                ) : (
                  <ArrowDownRight className="w-4 h-4 text-amber-400" />
                )}
              </div>
              <p className="text-2xl font-bold text-white">{s.value}</p>
              <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
              <p className="text-white/25 text-[11px] mt-1">{s.change}</p>
            </motion.div>
          ))}
        </div>
      )}

      {/* Platform Health */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <h2 className="text-white font-semibold text-lg mb-4 flex items-center gap-2">
          <Activity className="w-5 h-5 text-brand-400" />
          Platform Health
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/20">
            <div className="flex items-center gap-2 mb-1">
              <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-emerald-300 text-sm font-medium">All Systems Operational</span>
            </div>
            <p className="text-white/30 text-xs">API &middot; Database &middot; Redis &middot; CDN</p>
          </div>
          <div className={cn(
            "p-4 rounded-xl border",
            pendingModels.length > 0 ? "bg-amber-500/5 border-amber-500/20" : "bg-emerald-500/5 border-emerald-500/20"
          )}>
            <div className="flex items-center gap-2 mb-1">
              <Clock className={cn("w-4 h-4", pendingModels.length > 0 ? "text-amber-400" : "text-emerald-400")} />
              <span className={cn("text-sm font-medium", pendingModels.length > 0 ? "text-amber-300" : "text-emerald-300")}>
                {pendingModels.length} Models Pending
              </span>
            </div>
            {pendingModels.length > 0 && (
              <Link href="/admin/models" className="text-xs text-brand-400 hover:underline mt-0.5 block">
                Review now &rarr;
              </Link>
            )}
          </div>
          <div className={cn(
            "p-4 rounded-xl border",
            pendingReports > 0 ? "bg-red-500/5 border-red-500/20" : "bg-emerald-500/5 border-emerald-500/20"
          )}>
            <div className="flex items-center gap-2 mb-1">
              <Flag className={cn("w-4 h-4", pendingReports > 0 ? "text-red-400" : "text-emerald-400")} />
              <span className={cn("text-sm font-medium", pendingReports > 0 ? "text-red-300" : "text-emerald-300")}>
                {pendingReports} Open Reports
              </span>
            </div>
            {pendingReports > 0 && (
              <Link href="/admin/reports" className="text-xs text-brand-400 hover:underline mt-0.5 block">
                Review reports &rarr;
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* ─── Queue & Resources ─── */}
      {queueStatus && (
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6 mb-6">
          <h3 className="text-white font-semibold flex items-center gap-2 mb-4">
            <Activity className="w-4 h-4 text-cyan-400" />
            Sandbox Queue & Resources
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
            {[
              { label: "Available RAM", value: `${queueStatus.available_ram_gb?.toFixed(1) || "?"} GB`, color: queueStatus.can_launch ? "text-emerald-400" : "text-red-400" },
              { label: "Running", value: String(queueStatus.running?.length || 0), color: "text-blue-400" },
              { label: "Queued", value: String(queueStatus.queued?.length || 0), color: "text-amber-400" },
              { label: "Can Launch", value: queueStatus.can_launch ? "Yes" : "No", color: queueStatus.can_launch ? "text-emerald-400" : "text-red-400" },
            ].map((k) => (
              <div key={k.label} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.05]">
                <p className="text-white/30 text-[11px] mb-1">{k.label}</p>
                <p className={`text-lg font-bold ${k.color}`}>{k.value}</p>
              </div>
            ))}
          </div>
          <div className="flex gap-3">
            <button onClick={async () => {
              if (!confirm("Kill ALL running containers and clear queue?")) return;
              try { await api.post("/admin/queue/kill-all"); toast("All models killed", "success"); } catch { toast("Failed", "error"); }
            }} className="px-4 py-2 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 text-sm hover:bg-red-500/20 transition-all">
              Kill All Models
            </button>
            <button onClick={async () => {
              try { await api.post("/admin/queue/clear"); toast("Queue cleared", "success"); } catch { toast("Failed", "error"); }
            }} className="px-4 py-2 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-400 text-sm hover:bg-amber-500/20 transition-all">
              Clear Queue
            </button>
          </div>
        </div>
      )}

      {/* ─── Earnings Breakdown ─── */}
      {earnings && (
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6 mb-6">
          <h3 className="text-white font-semibold flex items-center gap-2 mb-4">
            <DollarSign className="w-4 h-4 text-emerald-400" />
            Platform Earnings
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {[
              { label: "Total Revenue", value: formatPrice(earnings.total_revenue), color: "text-white" },
              { label: "Devs Withdrawn", value: formatPrice(earnings.total_withdrawn), color: "text-blue-300" },
              { label: "Market Earned", value: formatPrice(earnings.total_fees), color: "text-emerald-400" },
              { label: "Dev Balance", value: formatPrice(earnings.dev_balance), color: "text-amber-300" },
            ].map((k) => (
              <div key={k.label} className="p-3 rounded-xl bg-white/[0.02] border border-white/[0.05]">
                <p className="text-white/30 text-[11px] mb-1">{k.label}</p>
                <p className={`text-lg font-bold ${k.color}`}>{k.value}</p>
              </div>
            ))}
          </div>
          {earnings.pending_withdrawals > 0 && (
            <p className="text-amber-400/60 text-xs mt-3">
              {formatPrice(earnings.pending_withdrawals)} in pending withdrawals awaiting approval
            </p>
          )}
        </div>
      )}

      {/* ─── Deep Analytics ─────────────────────────────────── */} 
      {analytics && (
        <>  
          {/* Revenue KPI Row */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {[
              { label: "Revenue 30d", value: formatPrice(analytics.revenue_30d), icon: DollarSign, sub: `${analytics.revenue_last_30d > 0 ? (analytics.revenue_30d > analytics.revenue_last_30d ? "↑" : "↓") : ""} vs last 30d`, color: "from-emerald-500 to-teal-600" },
              { label: "Avg Transaction", value: formatPrice(analytics.avg_transaction), icon: TrendingUp, sub: `${analytics.buys} buys · ${analytics.rents} rents`, color: "from-blue-500 to-cyan-600" },
              { label: "Active Rentals", value: String(analytics.active_rentals), icon: Clock, sub: `${analytics.new_users_week} new users this week`, color: "from-amber-500 to-orange-600" },
              { label: "Developers", value: String(analytics.total_developers), icon: Users, sub: `${analytics.new_users_month} users in 30d`, color: "from-purple-500 to-indigo-600" },
            ].map((k, i) => (
              <motion.div key={k.label} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.06 }} className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-5">
                <div className={`w-9 h-9 rounded-xl bg-gradient-to-br ${k.color} flex items-center justify-center mb-3`}>
                  <k.icon className="w-4 h-4 text-white" />
                </div>
                <p className="text-2xl font-bold text-white">{k.value}</p>
                <p className="text-white/40 text-xs mt-0.5">{k.label}</p>
                <p className="text-white/20 text-[10px] mt-1">{k.sub}</p>
              </motion.div>
            ))}
          </div>

          {/* Revenue Chart */}
          {analytics.revenue_chart?.length > 0 && (
            <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
              <h3 className="text-white font-semibold flex items-center gap-2 mb-5">
                <BarChart3 className="w-4 h-4 text-emerald-400" />
                Revenue Last 30 Days
              </h3>
              <div className="flex items-end gap-1 h-40">
                {(analytics.revenue_chart as any[]).slice(-30).map((day: any, i: number) => {
                  const maxRev = Math.max(...(analytics.revenue_chart as any[]).map((d: any) => d.revenue), 1);
                  const h = (day.revenue / maxRev) * 100;
                  return (
                    <div key={i} className="flex-1 flex flex-col items-center justify-end h-full">
                      <span className="text-[9px] text-white/20 mb-1">{day.revenue > 0 ? `$${day.revenue.toFixed(0)}` : ""}</span>
                      <div className="w-full bg-gradient-to-t from-emerald-500/60 to-emerald-500/20 rounded-t-sm hover:from-emerald-400 hover:to-emerald-300/40 transition-all" style={{ height: `${Math.max(h, 2)}%` }} title={`${day.date}: $${day.revenue} (${day.txns} txns)`} />
                    </div>
                  );
                })}
              </div>
              <div className="flex justify-between mt-2 text-[10px] text-white/20">
                <span>30 days ago</span>
                <span>Today</span>
              </div>
            </div>
          )}

          {/* Top Models + Categories */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Top Models */}
            {analytics.top_models?.length > 0 && (
              <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
                <h3 className="text-white font-semibold flex items-center gap-2 mb-4">
                  <Flame className="w-4 h-4 text-orange-400" />
                  Top Sellers
                </h3>
                <div className="space-y-2">
                  {(analytics.top_models as any[]).map((m: any, i: number) => (
                    <div key={i} className="flex items-center justify-between p-2.5 rounded-lg bg-white/[0.02]">
                      <div className="flex-1 min-w-0">
                        <p className="text-white text-sm truncate">{m.name}</p>
                        <p className="text-white/20 text-xs">{m.sales} sales</p>
                      </div>
                      <span className="text-emerald-300 text-xs font-mono ml-2">{formatPrice(m.revenue)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Top Developers */}
            {analytics.top_developers?.length > 0 && (
              <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
                <h3 className="text-white font-semibold flex items-center gap-2 mb-4">
                  <Users className="w-4 h-4 text-purple-400" />
                  Top Developers
                </h3>
                <div className="space-y-2">
                  {(analytics.top_developers as any[]).map((d: any, i: number) => (
                    <div key={i} className="flex items-center justify-between p-2.5 rounded-lg bg-white/[0.02]">
                      <div>
                        <p className="text-white text-sm">{d.name || d.username}</p>
                        <p className="text-white/20 text-xs">{d.sales} sales</p>
                      </div>
                      <span className="text-purple-300 text-xs font-mono">{formatPrice(d.revenue)}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Category Breakdown */}
            {analytics.categories?.length > 0 && (
              <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
                <h3 className="text-white font-semibold flex items-center gap-2 mb-4">
                  <ShoppingBag className="w-4 h-4 text-brand-400" />
                  By Category
                </h3>
                <div className="space-y-3">
                  {(analytics.categories as any[]).map((c: any) => {
                    const max = Math.max(...(analytics.categories as any[]).map((x: any) => x.count), 1);
                    const pct = (c.count / max) * 100;
                    return (
                      <div key={c.category}>
                        <div className="flex items-center justify-between text-xs mb-1">
                          <span className="text-white/60 capitalize">{c.category}</span>
                          <span className="text-white/30">{c.count}</span>
                        </div>
                        <div className="h-1.5 rounded-full bg-white/5 overflow-hidden">
                          <div className="h-full rounded-full bg-gradient-to-r from-brand-500 to-purple-500 transition-all" style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </div>
        </>
      )}

      {/* Quick Stats Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Models */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-white font-semibold flex items-center gap-2">
              <Bot className="w-4 h-4 text-purple-400" />
              Recent Models
            </h3>
            <Link href="/admin/models" className="text-xs text-brand-400 hover:underline">View all &rarr;</Link>
          </div>
          <div className="space-y-2">
            {allModels.slice(0, 6).map((m) => (
              <div key={m.id} className="flex items-center justify-between p-3 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all">
                <div className="flex-1 min-w-0">
                  <p className="text-white text-sm font-medium truncate">{m.name}</p>
                  <p className="text-white/30 text-xs">by {m.developer?.username} &middot; {m.category}</p>
                </div>
                <span className={cn(
                  "px-2 py-0.5 rounded-full text-[10px] font-bold ml-2",
                  m.status === "approved" ? "bg-emerald-500/20 text-emerald-400" :
                  m.status === "pending" ? "bg-amber-500/20 text-amber-400" :
                  "bg-red-500/20 text-red-400"
                )}>
                  {m.status}
                </span>
              </div>
            ))}
            {allModels.length === 0 && (
              <div className="text-center py-8 text-white/20 text-sm">No models yet</div>
            )}
          </div>
        </div>

        {/* Recent Users */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-white font-semibold flex items-center gap-2">
              <Users className="w-4 h-4 text-blue-400" />
              Recent Users
            </h3>
            <Link href="/admin/users" className="text-xs text-brand-400 hover:underline">View all &rarr;</Link>
          </div>
          <div className="space-y-2">
            {allUsers.slice(0, 6).map((u) => (
              <div key={u.id} className="flex items-center justify-between p-3 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all">
                <div className="flex items-center gap-3">
                  <div className={cn(
                    "w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-white",
                    u.role === "admin" ? "bg-gradient-to-br from-red-500 to-pink-600" :
                    u.role === "developer" ? "bg-gradient-to-br from-purple-500 to-indigo-600" :
                    "bg-gradient-to-br from-brand-500 to-blue-600"
                  )}>
                    {(u.username || "U")[0].toUpperCase()}
                  </div>
                  <div>
                    <p className="text-white text-sm font-medium">{u.username}</p>
                    <p className="text-white/30 text-xs">{u.email}</p>
                  </div>
                </div>
                <span className={cn(
                  "px-2 py-0.5 rounded-full text-[10px] font-bold",
                  u.role === "admin" ? "bg-red-500/20 text-red-400" :
                  u.role === "developer" ? "bg-purple-500/20 text-purple-400" :
                  "bg-white/10 text-white/50"
                )}>
                  {u.role}
                </span>
              </div>
            ))}
            {allUsers.length === 0 && (
              <div className="text-center py-8 text-white/20 text-sm">No users yet</div>
            )}
          </div>
        </div>
      </div>

      {/* Revenue Quick View */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-white font-semibold flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-emerald-400" />
            Latest Transactions
          </h3>
          <Link href="/admin/payments" className="text-xs text-brand-400 hover:underline">View all &rarr;</Link>
        </div>
        {purchases.length === 0 ? (
          <div className="text-center py-8 text-white/20 text-sm">No transactions yet</div>
        ) : (
          <div className="space-y-2">
            {purchases.slice(0, 5).map((p) => (
              <div key={p.id} className="flex items-center justify-between p-3 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                <div>
                  <p className="text-white text-sm font-mono">{p.id.slice(0, 12)}...</p>
                  <p className="text-white/30 text-xs">{p.created_at ? formatDate(p.created_at) : "\u2014"}</p>
                </div>
                <div className="text-right">
                  <p className="text-white font-semibold text-sm">{formatPrice(p.amount)}</p>
                  <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/20 text-emerald-400">{p.status}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
