"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { User as UserIcon, Mail, Building2, Globe, FileText, Save, ArrowLeft, Lock, Eye, EyeOff } from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/components/ui/Toaster";
import api from "@/lib/api";

export default function ProfilePage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [isLoading, setIsLoading] = useState(false);
  const [passForm, setPassForm] = useState({ current_password: "", new_password: "" });
  const [showPass, setShowPass] = useState(false);
  const [passLoading, setPassLoading] = useState(false);
  const [form, setForm] = useState({
    full_name: "",
    bio: "",
    company: "",
    website: "",
    avatar_url: "",
  });

  useEffect(() => {
    loadFromStorage();
  }, []);

  useEffect(() => {
    if (user) {
      setForm({
        full_name: user.full_name || "",
        bio: user.bio || "",
        company: user.company || "",
        website: user.website || "",
        avatar_url: user.avatar_url || "",
      });
    }
  }, [user]);

  const set = (k: string, v: string) => setForm((p) => ({ ...p, [k]: v }));

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);
    try {
      const { data } = await api.patch("/users/me", form);
      // Update localStorage
      localStorage.setItem("user", JSON.stringify(data));
      useAuthStore.setState({ user: data });
      toast("Profile updated successfully", "success");
    } catch (err: any) {
      toast(err.response?.data?.detail || "Update failed", "error");
    } finally {
      setIsLoading(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!passForm.current_password || !passForm.new_password) {
      toast("Both fields are required", "error");
      return;
    }
    setPassLoading(true);
    try {
      await api.post("/users/change-password", passForm);
      setPassForm({ current_password: "", new_password: "" });
      toast("Password changed successfully", "success");
    } catch (err: any) {
      toast(err.response?.data?.detail || "Failed to change password", "error");
    } finally {
      setPassLoading(false);
    }
  };

  if (!user) {
    return (
      <div className="min-h-screen flex items-center justify-center pt-16">
        <div className="text-center">
          <p className="text-white/50 text-lg">Please sign in to view your profile</p>
          <button onClick={() => router.push("/auth/login")} className="btn-primary mt-4">
            Sign In
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen pt-24 px-4 pb-12">
      <div className="max-w-2xl mx-auto">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}>
          {/* Header */}
          <button
            onClick={() => router.back()}
            className="flex items-center gap-2 text-white/40 hover:text-white/70 mb-6 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          <h1 className="text-3xl font-bold text-white mb-2">Edit Profile</h1>
          <p className="text-white/40 mb-8">Update your personal information</p>

          {/* Info Card */}
          <div className="glass-card p-4 mb-6 flex items-center gap-4">
            <div className="w-14 h-14 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-white font-bold text-xl">
              {user.username[0].toUpperCase()}
            </div>
            <div>
              <p className="text-white font-semibold">@{user.username}</p>
              <p className="text-white/40 text-sm">{user.email}</p>
              <span className="inline-block mt-1 px-2 py-0.5 text-xs rounded-full bg-brand-500/20 text-brand-300 capitalize">
                {user.role}
              </span>
            </div>
          </div>

          {/* Form */}
          <div className="glass-card p-8">
            <form onSubmit={handleSubmit} className="space-y-5">
              {/* Full Name */}
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Full Name</label>
                <div className="relative">
                  <UserIcon className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                  <input
                    type="text"
                    value={form.full_name}
                    onChange={(e) => set("full_name", e.target.value)}
                    placeholder="Ahmed Abdelmalak"
                    className="input pl-10"
                  />
                </div>
              </div>

              {/* Bio */}
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Bio</label>
                <div className="relative">
                  <FileText className="absolute left-3.5 top-3 w-4 h-4 text-white/30" />
                  <textarea
                    value={form.bio}
                    onChange={(e) => set("bio", e.target.value)}
                    placeholder="Tell us about yourself..."
                    rows={3}
                    className="input pl-10 resize-none"
                  />
                </div>
              </div>

              {/* Company */}
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Company</label>
                <div className="relative">
                  <Building2 className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                  <input
                    type="text"
                    value={form.company}
                    onChange={(e) => set("company", e.target.value)}
                    placeholder="Acme Inc."
                    className="input pl-10"
                  />
                </div>
              </div>

              {/* Website */}
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Website</label>
                <div className="relative">
                  <Globe className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
                  <input
                    type="url"
                    value={form.website}
                    onChange={(e) => set("website", e.target.value)}
                    placeholder="https://example.com"
                    className="input pl-10"
                  />
                </div>
              </div>

              {/* Avatar URL */}
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Avatar URL</label>
                <input
                  type="url"
                  value={form.avatar_url}
                  onChange={(e) => set("avatar_url", e.target.value)}
                  placeholder="https://example.com/avatar.png"
                  className="input"
                />
              </div>

              <button
                type="submit"
                disabled={isLoading}
                className="btn-primary w-full justify-center py-3.5"
              >
                {isLoading ? (
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    <Save className="w-4 h-4" />
                    Save Changes
                  </>
                )}
              </button>
            </form>
          </div>
        </motion.div>

        {/* Change Password */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="glass-card p-8"
        >
          <h2 className="text-white font-semibold mb-2 flex items-center gap-2">
            <Lock className="w-5 h-5 text-brand-400" />
            Change Password
          </h2>
          <p className="text-white/40 text-sm mb-6">Update your account password</p>

          <form onSubmit={handleChangePassword} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">Current Password</label>
                <input
                  type="password"
                  value={passForm.current_password}
                  onChange={(e) => setPassForm((p) => ({ ...p, current_password: e.target.value }))}
                  placeholder="••••••••"
                  className="input"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-white/60 mb-2">New Password</label>
                <div className="relative">
                  <input
                    type={showPass ? "text" : "password"}
                    value={passForm.new_password}
                    onChange={(e) => setPassForm((p) => ({ ...p, new_password: e.target.value }))}
                    placeholder="Min 8 chars, 1 uppercase, 1 number"
                    className="input pr-10"
                  />
                  <button type="button" onClick={() => setShowPass(!showPass)} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60">
                    {showPass ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>
            </div>
            <button type="submit" disabled={passLoading} className="btn-primary py-2.5 px-5">
              {passLoading ? <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : "Update Password"}
            </button>
          </form>
        </motion.div>
      </div>
    </div>
  );
}
