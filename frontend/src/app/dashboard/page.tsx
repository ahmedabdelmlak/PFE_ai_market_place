"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  ShoppingBag, Library, User, Calendar,
  Clock, ChevronRight, Bot, ArrowRight
} from "lucide-react";
import api from "@/lib/api";
import { Purchase } from "@/types";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { formatDate, formatPrice, cn } from "@/lib/utils";
import Link from "next/link";

export default function DashboardPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [purchases, setPurchases] = useState<Purchase[]>([]);
  const [libraryCount, setLibraryCount] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFromStorage();
    if (!useAuthStore.getState().user) {
      router.push("/auth/login");
      return;
    }
    Promise.all([
      api.get("/payments/my-purchases"),
      api.get("/payments/library"),
    ])
      .then(([purchasesRes, libraryRes]) => {
        setPurchases(purchasesRes.data);
        setLibraryCount(libraryRes.data.length);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  if (!user) return null;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-5xl mx-auto px-4 sm:px-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white">My Library</h1>
            <p className="text-white/40 mt-1">Your purchased and rented AI models</p>
          </div>
          <div className="flex gap-2">
            <Link href="/library" className="btn-primary py-2 px-4 text-sm">
              <Library className="w-4 h-4" />
              My Library
            </Link>
            <Link href="/profile" className="btn-secondary py-2 px-4 text-sm">
              <User className="w-4 h-4" />
              Edit Profile
            </Link>
          </div>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
          {[
            { label: "My Models", value: libraryCount, icon: Library, color: "from-emerald-500 to-teal-600" },
            { label: "Total Spent", value: formatPrice(purchases.reduce((s, p) => s + (p.status === "completed" ? p.amount : 0), 0)), icon: ShoppingBag, color: "from-brand-500 to-purple-600" },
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

        {/* Purchase History */}
        <div className="glass-card p-6">
          <h2 className="text-white font-semibold mb-5 flex items-center gap-2">
            <ShoppingBag className="w-5 h-5 text-brand-400" />
            Purchase History
          </h2>

          {loading ? (
            <div className="space-y-3">
              {[1, 2, 3].map((i) => (
                <div key={i} className="h-16 bg-white/3 rounded-xl animate-pulse" />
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
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-lg bg-brand-500/20 flex items-center justify-center">
                        <ShoppingBag className="w-4 h-4 text-brand-400" />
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
                </div>
              ))}
            </div>
          )}

          {libraryCount > 0 && (
            <div className="mt-6 pt-4 border-t border-white/5 text-center">
              <Link href="/library" className="text-brand-400 hover:text-brand-300 text-sm flex items-center justify-center gap-1 transition-colors">
                View all {libraryCount} models in My Library
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
