"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  ShoppingBag, Key, User, Calendar, Copy, CheckCheck,
  Clock, ChevronRight, Bot
} from "lucide-react";
import api from "@/lib/api";
import { Purchase, User as UserType } from "@/types";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { formatDate, formatPrice, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";
import Link from "next/link";

export default function DashboardPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [purchases, setPurchases] = useState<Purchase[]>([]);
  const [loading, setLoading] = useState(true);
  const [copiedKey, setCopiedKey] = useState<string | null>(null);

  useEffect(() => {
    loadFromStorage();
    if (!useAuthStore.getState().user) {
      router.push("/auth/login");
      return;
    }
    api.get("/payments/my-purchases")
      .then((r) => setPurchases(r.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const copyKey = async (key: string) => {
    await navigator.clipboard.writeText(key);
    setCopiedKey(key);
    toast("License key copied!", "success");
    setTimeout(() => setCopiedKey(null), 2000);
  };

  if (!user) return null;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-5xl mx-auto px-4 sm:px-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white">Dashboard</h1>
            <p className="text-white/40 mt-1">Welcome back, {user.full_name || user.username}</p>
          </div>
          <Link href="/profile" className="btn-secondary py-2 px-4 text-sm">
            <User className="w-4 h-4" />
            Edit Profile
          </Link>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
          {[
            { label: "Purchases", value: purchases.length, icon: ShoppingBag, color: "from-brand-500 to-purple-600" },
            { label: "Active Licenses", value: purchases.filter((p) => p.status === "completed").length, icon: Key, color: "from-emerald-500 to-teal-600" },
            { label: "Member Since", value: formatDate(user.created_at).split(",")[0], icon: Calendar, color: "from-amber-500 to-orange-600" },
          ].map((s, i) => (
            <motion.div
              key={s.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.1 }}
              className="glass-card p-5"
            >
              <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${s.color} flex items-center justify-center mb-3`}>
                <s.icon className="w-5 h-5 text-white" />
              </div>
              <div className="text-2xl font-bold text-white">{s.value}</div>
              <div className="text-white/40 text-sm mt-0.5">{s.label}</div>
            </motion.div>
          ))}
        </div>

        {/* Purchases */}
        <div className="glass-card p-6">
          <h2 className="text-white font-semibold mb-5 flex items-center gap-2">
            <ShoppingBag className="w-5 h-5 text-brand-400" />
            My Purchases
          </h2>

          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-20 bg-white/3 rounded-xl animate-pulse" />
              ))}
            </div>
          ) : purchases.length === 0 ? (
            <div className="text-center py-12">
              <Bot className="w-12 h-12 text-white/10 mx-auto mb-3" />
              <p className="text-white/40 mb-4">No purchases yet</p>
              <Link href="/marketplace" className="btn-primary py-2 px-4 text-sm">
                Browse Marketplace
                <ChevronRight className="w-4 h-4" />
              </Link>
            </div>
          ) : (
            <div className="space-y-3">
              {purchases.map((p) => (
                <div key={p.id} className="p-4 rounded-xl bg-white/3 border border-white/5 hover:border-white/10 transition-all">
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-lg bg-brand-500/20 flex items-center justify-center">
                        <Key className="w-4 h-4 text-brand-400" />
                      </div>
                      <div>
                        <p className="text-white text-sm font-medium">
                          {formatPrice(p.amount)}
                        </p>
                        <p className="text-white/30 text-xs flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {formatDate(p.created_at)}
                        </p>
                      </div>
                    </div>
                    <span className={cn(
                      "badge text-xs",
                      p.status === "completed" ? "badge-green" : "badge-yellow"
                    )}>
                      {p.status}
                    </span>
                  </div>
                  {p.license_key && (
                    <div className="flex items-center gap-2 mt-2">
                      <code className="flex-1 text-xs font-mono text-white/40 bg-black/20 px-3 py-2 rounded-lg truncate">
                        {p.license_key}
                      </code>
                      <button
                        onClick={() => copyKey(p.license_key!)}
                        className="p-2 rounded-lg hover:bg-white/5 text-white/40 hover:text-white transition-all"
                      >
                        {copiedKey === p.license_key ? (
                          <CheckCheck className="w-4 h-4 text-emerald-400" />
                        ) : (
                          <Copy className="w-4 h-4" />
                        )}
                      </button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
