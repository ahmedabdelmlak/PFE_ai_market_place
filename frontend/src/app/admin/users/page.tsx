"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import {
  Users, Search, ChevronDown, CheckCircle2, XCircle,
  Ban, UserCheck, Trash2, Shield,
} from "lucide-react";
import api from "@/lib/api";
import { User as UserType } from "@/types";
import { formatDate, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

export default function AdminUsersPage() {
  const [users, setUsers] = useState<UserType[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState("all");
  const [roleDropdown, setRoleDropdown] = useState<string | null>(null);

  useEffect(() => { fetchUsers(); }, []);

  const fetchUsers = async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/users");
      setUsers(data);
    } catch { } finally { setLoading(false); }
  };

  const changeRole = async (userId: string, role: string) => {
    try {
      await api.patch(`/admin/users/${userId}/role?role=${role}`);
      toast(`Role changed to ${role}`, "success");
      setUsers((u) => u.map((x) => (x.id === userId ? { ...x, role: role as any } : x)));
      setRoleDropdown(null);
    } catch { toast("Error changing role", "error"); }
  };

  const toggleActive = async (userId: string) => {
    try {
      const { data } = await api.patch(`/admin/users/${userId}/toggle-active`);
      toast(data.message, "success");
      setUsers((u) => u.map((x) => (x.id === userId ? { ...x, is_active: data.is_active } : x)));
    } catch { toast("Error toggling user status", "error"); }
  };

  const deleteUser = async (userId: string) => {
    if (!confirm("Delete this user permanently? This cannot be undone.")) return;
    try {
      await api.delete(`/admin/users/${userId}`);
      toast("User deleted", "success");
      setUsers((u) => u.filter((x) => x.id !== userId));
    } catch { toast("Error deleting user", "error"); }
  };

  const filtered = users.filter((u) => {
    const matchSearch = !search || u.username.toLowerCase().includes(search.toLowerCase()) ||
      u.email.toLowerCase().includes(search.toLowerCase()) ||
      (u.full_name || "").toLowerCase().includes(search.toLowerCase());
    const matchRole = roleFilter === "all" || u.role === roleFilter;
    return matchSearch && matchRole;
  });

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        {[1, 2, 3, 4, 5].map((i) => <div key={i} className="h-16 bg-white/5 rounded-xl animate-pulse" />)}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">User Management</h1>
        <p className="text-white/40 text-sm mt-1">Manage all platform users, roles, and access</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Total Users", value: users.length, color: "text-blue-400" },
          { label: "Admins", value: users.filter((u) => u.role === "admin").length, color: "text-red-400" },
          { label: "Developers", value: users.filter((u) => u.role === "developer").length, color: "text-purple-400" },
          { label: "Banned", value: users.filter((u) => !u.is_active).length, color: "text-amber-400" },
        ].map((s) => (
          <div key={s.label} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
            <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
            <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-5 gap-4">
          <div className="flex items-center gap-2">
            <h2 className="text-white font-semibold text-lg flex items-center gap-2">
              <Users className="w-5 h-5 text-blue-400" />
              All Users ({filtered.length})
            </h2>
          </div>
          <div className="flex items-center gap-3">
            <div className="flex gap-1 p-0.5 rounded-lg bg-white/5 border border-white/[0.08]">
              {["all", "user", "developer", "admin"].map((f) => (
                <button key={f} onClick={() => setRoleFilter(f)}
                  className={cn(
                    "px-3 py-1.5 rounded-md text-xs font-medium transition-all capitalize",
                    roleFilter === f ? "bg-brand-600 text-white" : "text-white/40 hover:text-white"
                  )}>
                  {f}
                </button>
              ))}
            </div>
            <div className="relative w-60">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
              <input
                type="text"
                placeholder="Search users..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="input pl-9 py-2 text-sm"
              />
            </div>
          </div>
        </div>

        {/* Table Header */}
        <div className="hidden lg:grid grid-cols-12 gap-4 px-4 py-2 text-xs text-white/30 font-medium border-b border-white/[0.06] mb-2">
          <div className="col-span-3">User</div>
          <div className="col-span-3">Email</div>
          <div className="col-span-1">Role</div>
          <div className="col-span-1">Verified</div>
          <div className="col-span-1">Status</div>
          <div className="col-span-1">Joined</div>
          <div className="col-span-2 text-right">Actions</div>
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12">
            <Users className="w-12 h-12 text-white/10 mx-auto mb-3" />
            <p className="text-white/30">No users found</p>
          </div>
        ) : (
          <div className="space-y-1">
            {filtered.map((u) => (
              <motion.div
                key={u.id}
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                className="lg:grid lg:grid-cols-12 gap-4 items-center p-3 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all"
              >
                <div className="lg:col-span-3 flex items-center gap-3 min-w-0">
                  <div className={cn(
                    "w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold text-white flex-shrink-0",
                    u.role === "admin" ? "bg-gradient-to-br from-red-500 to-pink-600" :
                    u.role === "developer" ? "bg-gradient-to-br from-purple-500 to-indigo-600" :
                    "bg-gradient-to-br from-brand-500 to-blue-600"
                  )}>
                    {(u.username || "U")[0].toUpperCase()}
                  </div>
                  <div className="min-w-0">
                    <p className="text-white text-sm font-medium truncate">{u.full_name || u.username}</p>
                    <p className="text-white/30 text-xs truncate">@{u.username}</p>
                  </div>
                </div>

                <div className="lg:col-span-3 text-white/50 text-sm truncate mt-1 lg:mt-0">{u.email}</div>

                <div className="lg:col-span-1 relative mt-2 lg:mt-0">
                  <button
                    onClick={() => setRoleDropdown(roleDropdown === u.id ? null : u.id)}
                    className={cn(
                      "flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-bold transition-all border",
                      u.role === "admin" ? "bg-red-500/15 border-red-500/20 text-red-400" :
                      u.role === "developer" ? "bg-purple-500/15 border-purple-500/20 text-purple-400" :
                      "bg-white/5 border-white/10 text-white/50"
                    )}
                  >
                    {u.role}
                    <ChevronDown className="w-3 h-3" />
                  </button>
                  {roleDropdown === u.id && (
                    <div className="absolute top-full left-0 mt-1 bg-[#0e0e1c] border border-white/10 rounded-xl shadow-2xl z-50 overflow-hidden min-w-[130px]">
                      {(["user", "developer", "admin"] as const).map((r) => (
                        <button key={r} onClick={() => changeRole(u.id, r)}
                          className={cn(
                            "w-full text-left px-3 py-2 text-sm transition-all capitalize",
                            u.role === r ? "bg-brand-600/20 text-brand-300" : "text-white/60 hover:bg-white/5 hover:text-white"
                          )}>
                          {r}
                        </button>
                      ))}
                    </div>
                  )}
                </div>

                <div className="lg:col-span-1 mt-1 lg:mt-0">
                  {u.is_verified ? <CheckCircle2 className="w-4 h-4 text-emerald-400" /> : <XCircle className="w-4 h-4 text-white/20" />}
                </div>

                <div className="lg:col-span-1 mt-1 lg:mt-0">
                  <span className={cn(
                    "px-2 py-0.5 rounded-full text-[10px] font-bold",
                    u.is_active ? "bg-emerald-500/20 text-emerald-400" : "bg-red-500/20 text-red-400"
                  )}>
                    {u.is_active ? "Active" : "Banned"}
                  </span>
                </div>

                <div className="lg:col-span-1 text-white/30 text-xs mt-1 lg:mt-0">{formatDate(u.created_at)}</div>

                <div className="lg:col-span-2 flex items-center lg:justify-end gap-1 mt-2 lg:mt-0">
                  <button
                    onClick={() => toggleActive(u.id)}
                    className={cn(
                      "flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium transition-all border",
                      u.is_active
                        ? "bg-red-500/5 border-red-500/15 text-red-400/70 hover:bg-red-500/15 hover:text-red-400"
                        : "bg-emerald-500/5 border-emerald-500/15 text-emerald-400/70 hover:bg-emerald-500/15 hover:text-emerald-400"
                    )}
                  >
                    {u.is_active ? <><Ban className="w-3.5 h-3.5" /> Ban</> : <><UserCheck className="w-3.5 h-3.5" /> Activate</>}
                  </button>
                  <button
                    onClick={() => deleteUser(u.id)}
                    className="p-1.5 rounded-lg hover:bg-red-500/10 text-white/20 hover:text-red-400 transition-all"
                    title="Delete user"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>

      {/* Click-away */}
      {roleDropdown && <div className="fixed inset-0 z-40" onClick={() => setRoleDropdown(null)} />}
    </div>
  );
}
