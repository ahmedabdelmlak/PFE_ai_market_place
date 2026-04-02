"use client";

import { useEffect, useState } from "react";
import {
  DollarSign, BarChart3, TrendingUp, Search,
} from "lucide-react";
import api from "@/lib/api";
import { AdminPurchase, PlatformStats } from "@/types";
import { formatPrice, formatDate, cn } from "@/lib/utils";

export default function AdminPaymentsPage() {
  const [purchases, setPurchases] = useState<AdminPurchase[]>([]);
  const [stats, setStats] = useState<PlatformStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    (async () => {
      setLoading(true);
      try {
        const [pRes, sRes] = await Promise.all([
          api.get("/admin/purchases"),
          api.get("/admin/stats"),
        ]);
        setPurchases(pRes.data);
        setStats(sRes.data);
      } catch { } finally { setLoading(false); }
    })();
  }, []);

  const filtered = search
    ? purchases.filter((p) =>
        p.id.includes(search) ||
        (p.user_name || "").toLowerCase().includes(search.toLowerCase()) ||
        (p.user_email || "").toLowerCase().includes(search.toLowerCase()) ||
        (p.model_name || "").toLowerCase().includes(search.toLowerCase())
      )
    : purchases;

  const avgTransaction = purchases.length > 0
    ? purchases.reduce((s, p) => s + p.amount, 0) / purchases.length
    : 0;

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        <div className="grid grid-cols-3 gap-4">
          {[1, 2, 3].map((i) => <div key={i} className="h-28 bg-white/5 rounded-2xl animate-pulse" />)}
        </div>
        <div className="h-64 bg-white/5 rounded-2xl animate-pulse" />
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Payments & Revenue</h1>
        <p className="text-white/40 text-sm mt-1">Track all transactions and platform revenue</p>
      </div>

      {/* Revenue Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-5">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/20 flex items-center justify-center">
              <DollarSign className="w-4 h-4 text-emerald-400" />
            </div>
            <span className="text-white/40 text-sm">Total Revenue</span>
          </div>
          <p className="text-3xl font-bold text-white">{formatPrice(stats?.total_revenue || 0)}</p>
        </div>
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-5">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-8 h-8 rounded-lg bg-blue-500/20 flex items-center justify-center">
              <BarChart3 className="w-4 h-4 text-blue-400" />
            </div>
            <span className="text-white/40 text-sm">Transactions</span>
          </div>
          <p className="text-3xl font-bold text-white">{purchases.length}</p>
        </div>
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-5">
          <div className="flex items-center gap-2 mb-3">
            <div className="w-8 h-8 rounded-lg bg-purple-500/20 flex items-center justify-center">
              <TrendingUp className="w-4 h-4 text-purple-400" />
            </div>
            <span className="text-white/40 text-sm">Avg. Transaction</span>
          </div>
          <p className="text-3xl font-bold text-white">{formatPrice(avgTransaction)}</p>
        </div>
      </div>

      {/* Transactions Table */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <div className="flex items-center justify-between mb-5">
          <h2 className="text-white font-semibold text-lg flex items-center gap-2">
            <DollarSign className="w-5 h-5 text-emerald-400" />
            Transaction History ({filtered.length})
          </h2>
          <div className="relative w-60">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
            <input type="text" placeholder="Search by user or model..." value={search} onChange={(e) => setSearch(e.target.value)}
              className="input pl-9 py-2 text-sm" />
          </div>
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12">
            <DollarSign className="w-14 h-14 text-white/10 mx-auto mb-3" />
            <p className="text-white/40 text-lg">No transactions yet</p>
            <p className="text-white/20 text-sm mt-1">Revenue will appear here when users purchase models</p>
          </div>
        ) : (
          <>
            <div className="hidden lg:grid grid-cols-12 gap-4 px-4 py-2 text-xs text-white/30 font-medium border-b border-white/[0.06] mb-2">
              <div className="col-span-3">User</div>
              <div className="col-span-3">Model</div>
              <div className="col-span-2">Amount</div>
              <div className="col-span-1">Status</div>
              <div className="col-span-3">Date</div>
            </div>
            <div className="space-y-1 max-h-[600px] overflow-y-auto">
              {filtered.map((p) => (
                <div key={p.id} className="lg:grid lg:grid-cols-12 gap-4 items-center px-4 py-3 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all">
                  <div className="lg:col-span-3 truncate">
                    <p className="text-white text-sm font-medium truncate">{p.user_name || "Unknown"}</p>
                    <p className="text-white/30 text-xs truncate">{p.user_email || p.user_id.substring(0, 12)}</p>
                  </div>
                  <div className="lg:col-span-3 text-white/60 text-sm truncate">{p.model_name || p.model_id.substring(0, 12)}</div>
                  <div className="lg:col-span-2 text-white font-medium text-sm">{formatPrice(p.amount)}</div>
                  <div className="lg:col-span-1">
                    <span className={cn(
                      "px-2 py-0.5 rounded-full text-[10px] font-bold",
                      p.status === "completed" ? "bg-emerald-500/20 text-emerald-400" :
                      p.status === "refunded" ? "bg-amber-500/20 text-amber-400" :
                      "bg-white/10 text-white/50"
                    )}>{p.status}</span>
                  </div>
                  <div className="lg:col-span-2 text-white/30 text-xs">{p.created_at ? formatDate(p.created_at) : "\u2014"}</div>
                </div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
