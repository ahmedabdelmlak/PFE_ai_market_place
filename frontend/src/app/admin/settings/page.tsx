"use client";

import { useEffect, useState } from "react";
import { Settings, Server, Database, Shield, RefreshCcw } from "lucide-react";
import api from "@/lib/api";
import { cn } from "@/lib/utils";

export default function AdminSettingsPage() {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/admin/stats").then(({ data }) => setStats(data)).catch(() => {}).finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        {[1, 2, 3].map((i) => <div key={i} className="h-32 bg-white/5 rounded-xl animate-pulse" />)}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Platform Settings</h1>
        <p className="text-white/40 text-sm mt-1">System configuration and platform information</p>
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        {/* Platform Overview */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Server className="w-5 h-5 text-brand-400" />
            Platform Overview
          </h2>
          <div className="space-y-3">
            {[
              { label: "Total Users", value: stats?.total_users ?? "—" },
              { label: "Total Models", value: stats?.total_models ?? "—" },
              { label: "Approved Models", value: stats?.approved_models ?? "—" },
              { label: "Pending Models", value: stats?.pending_models ?? "—" },
              { label: "Total Revenue", value: stats?.total_revenue ? `$${Number(stats.total_revenue).toFixed(2)}` : "$0.00" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between py-2 border-b border-white/[0.04] last:border-0">
                <span className="text-white/50 text-sm">{row.label}</span>
                <span className="text-white font-semibold text-sm">{row.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Security */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Shield className="w-5 h-5 text-emerald-400" />
            Security Configuration
          </h2>
          <div className="space-y-3">
            {[
              { label: "Authentication", value: "JWT (HS256)" },
              { label: "Token Expiry", value: "30 minutes" },
              { label: "Password Hashing", value: "bcrypt" },
              { label: "Rate Limiting", value: "Enabled" },
              { label: "CORS", value: "Configured" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between py-2 border-b border-white/[0.04] last:border-0">
                <span className="text-white/50 text-sm">{row.label}</span>
                <span className="text-emerald-400/80 font-medium text-sm">{row.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Database */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Database className="w-5 h-5 text-amber-400" />
            Database & Storage
          </h2>
          <div className="space-y-3">
            {[
              { label: "Database", value: "PostgreSQL 16" },
              { label: "Cache", value: "Redis" },
              { label: "File Storage", value: "Local + Docker Volumes" },
              { label: "ORM", value: "SQLAlchemy (async)" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between py-2 border-b border-white/[0.04] last:border-0">
                <span className="text-white/50 text-sm">{row.label}</span>
                <span className="text-white font-medium text-sm">{row.value}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Services */}
        <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
          <h2 className="text-white font-semibold flex items-center gap-2 mb-5">
            <Settings className="w-5 h-5 text-purple-400" />
            Services
          </h2>
          <div className="space-y-3">
            {[
              { label: "API Framework", value: "FastAPI" },
              { label: "Frontend", value: "Next.js 14" },
              { label: "Reverse Proxy", value: "Nginx" },
              { label: "Containerization", value: "Docker Compose" },
              { label: "Sandbox Runner", value: "Isolated Docker" },
            ].map((row) => (
              <div key={row.label} className="flex items-center justify-between py-2 border-b border-white/[0.04] last:border-0">
                <span className="text-white/50 text-sm">{row.label}</span>
                <span className="text-white font-medium text-sm">{row.value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
