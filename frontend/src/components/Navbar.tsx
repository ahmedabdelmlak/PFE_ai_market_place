"use client";

import { useEffect, useState, useCallback } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  Bot, Search, Bell, ChevronDown, Menu, X,
  User, LogOut, Settings, Code2,
  CheckCircle2, XCircle, Clock, Info, Loader2,
  Rocket, Upload, TrendingUp, DollarSign, Sparkles, Users, ShoppingCart, Library,
} from "lucide-react";
import { useAuthStore } from "@/store/authStore";
import { useCartStore } from "@/store/cartStore";
import { cn } from "@/lib/utils";
import api from "@/lib/api";
import type { Notification as NotifType } from "@/types";

const NAV_LINKS = [
  { label: "Marketplace", href: "/marketplace" },
  { label: "Cart", href: "/cart", mobileOnly: true },
  { label: "Library", href: "/library" },
  { label: "Docs", href: "/docs" },
];

const NOTIF_ICONS: Record<string, JSX.Element> = {
  upload_testing: <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />,
  upload_passed: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  upload_failed: <XCircle className="w-4 h-4 text-red-400" />,
  model_approved: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  model_rejected: <XCircle className="w-4 h-4 text-red-400" />,
  info: <Info className="w-4 h-4 text-brand-400" />,
};

export default function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout, loadFromStorage, setUser } = useAuthStore();
  const cartCount = useCartStore((s) => s.count());
  const loadCart = useCartStore((s) => s.loadFromStorage);
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifications, setNotifications] = useState<NotifType[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [upgradeOpen, setUpgradeOpen] = useState(false);
  const [upgrading, setUpgrading] = useState(false);

  useEffect(() => {
    loadFromStorage();
    loadCart();
  }, []);

  // Poll unread count every 15s when logged in
  const fetchUnread = useCallback(async () => {
    try {
      const { data } = await api.get("/notifications/unread-count");
      setUnreadCount(data.unread);
    } catch {}
  }, []);

  useEffect(() => {
    if (!user) return;
    fetchUnread();
    const interval = setInterval(fetchUnread, 15000);
    return () => clearInterval(interval);
  }, [user, fetchUnread]);

  const fetchNotifications = async () => {
    try {
      const { data } = await api.get("/notifications");
      setNotifications(data);
    } catch {}
  };

  const handleBellClick = async () => {
    if (notifOpen) {
      setNotifOpen(false);
      return;
    }
    setUserMenuOpen(false);
    await fetchNotifications();
    setNotifOpen(true);
  };

  const markAllRead = async () => {
    try {
      await api.patch("/notifications/read-all");
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch {}
  };

  const openNotificationsPage = async (notif?: NotifType) => {
    try {
      if (notif && !notif.is_read) {
        await api.patch(`/notifications/${notif.id}/read`);
        setNotifications((prev) => prev.map((n) => (n.id === notif.id ? { ...n, is_read: true } : n)));
        setUnreadCount((c) => Math.max(0, c - 1));
      }
    } catch {}
    setNotifOpen(false);
    router.push("/notifications");
  };

  useEffect(() => {
    const fn = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", fn);
    return () => window.removeEventListener("scroll", fn);
  }, []);

  const handleLogout = () => {
    logout();
    router.push("/");
    setUserMenuOpen(false);
  };

  const handleBecomeDev = async () => {
    setUpgrading(true);
    try {
      const { data } = await api.patch("/users/me/become-developer");
      setUser(data);
      setUserMenuOpen(false);
      setUpgradeOpen(false);
    } catch (err: any) {
      /* error handled by toast in modal */
    } finally {
      setUpgrading(false);
    }
  };

  return (
    <>
    <header
      className={cn(
        "fixed top-0 left-0 right-0 z-50 transition-all duration-300",
        scrolled
          ? "bg-[#080812]/90 backdrop-blur-xl border-b border-white/5 shadow-lg"
          : "bg-transparent"
      )}
    >
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link href="/" className="flex items-center gap-2.5 group">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-lg shadow-brand-600/30 group-hover:shadow-brand-500/50 transition-shadow">
              <Bot className="w-5 h-5 text-white" />
            </div>
            <span className="font-bold text-lg tracking-tight">
              <span className="text-white">AI</span>
              <span className="gradient-text">Market</span>
            </span>
          </Link>

          {/* Desktop Nav */}
          <nav className="hidden md:flex items-center gap-1">
            {NAV_LINKS.filter(l => !(l as any).mobileOnly).map((link) => (
              <Link
                key={link.href}
                href={link.href}
                className={cn(
                  "px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200",
                  pathname === link.href
                    ? "text-brand-400 bg-brand-500/10"
                    : "text-white/60 hover:text-white hover:bg-white/5"
                )}
              >
                {link.label}
              </Link>
            ))}
          </nav>

          {/* Right Actions */}
          <div className="flex items-center gap-3">
            {/* Search */}
            <Link
              href="/marketplace"
              className="hidden sm:flex items-center gap-2 px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white/50 text-sm hover:bg-white/10 hover:text-white/70 transition-all w-40"
            >
              <Search className="w-3.5 h-3.5" />
              <span>Search...</span>
            </Link>

            {user ? (
              <>
                {/* Cart */}
                <Link href="/cart" className="relative p-2 rounded-lg hover:bg-white/5 text-white/60 hover:text-white transition-all">
                  <ShoppingCart className="w-5 h-5" />
                  {cartCount > 0 && (
                    <span className="absolute top-1 right-1 min-w-[16px] h-4 px-1 bg-amber-500 rounded-full text-[10px] font-bold text-white flex items-center justify-center">
                      {cartCount > 9 ? "9+" : cartCount}
                    </span>
                  )}
                </Link>

                {/* Notifications */}
                <div className="relative">
                  <button
                    onClick={handleBellClick}
                    className="relative p-2 rounded-lg hover:bg-white/5 text-white/60 hover:text-white transition-all"
                  >
                    <Bell className="w-5 h-5" />
                    {unreadCount > 0 && (
                      <span className="absolute top-1 right-1 min-w-[16px] h-4 px-1 bg-brand-500 rounded-full text-[10px] font-bold text-white flex items-center justify-center">
                        {unreadCount > 9 ? "9+" : unreadCount}
                      </span>
                    )}
                  </button>

                  <AnimatePresence>
                    {notifOpen && (
                      <motion.div
                        initial={{ opacity: 0, y: 8, scale: 0.96 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 8, scale: 0.96 }}
                        className="absolute right-0 mt-2 w-80 glass-card shadow-2xl z-50 overflow-hidden"
                      >
                        <div className="flex items-center justify-between px-4 py-3 border-b border-white/5">
                          <p className="text-sm font-medium text-white">Notifications</p>
                          {unreadCount > 0 && (
                            <button onClick={markAllRead} className="text-xs text-brand-400 hover:text-brand-300 transition-colors">
                              Mark all read
                            </button>
                          )}
                        </div>
                        <div className="max-h-80 overflow-y-auto">
                          {notifications.length === 0 ? (
                            <div className="py-8 text-center">
                              <Bell className="w-8 h-8 text-white/10 mx-auto mb-2" />
                              <p className="text-white/30 text-sm">No notifications</p>
                            </div>
                          ) : (
                            notifications.map((n) => (
                              <div
                                key={n.id}
                                onClick={() => openNotificationsPage(n)}
                                className={cn(
                                  "flex items-start gap-3 px-4 py-3 border-b border-white/3 transition-all cursor-pointer hover:bg-white/3",
                                  !n.is_read && "bg-brand-500/5"
                                )}
                              >
                                <div className="flex-shrink-0 mt-0.5">
                                  {NOTIF_ICONS[n.type] || NOTIF_ICONS.info}
                                </div>
                                <div className="flex-1 min-w-0">
                                  <p className={cn("text-sm font-medium", n.is_read ? "text-white/60" : "text-white")}>{n.title}</p>
                                  <p className="text-xs text-white/40 mt-0.5 line-clamp-2">{n.message}</p>
                                  <p className="text-[10px] text-white/20 mt-1">
                                    {n.created_at ? new Date(n.created_at).toLocaleString() : ""}
                                  </p>
                                </div>
                                {!n.is_read && (
                                  <div className="w-2 h-2 rounded-full bg-brand-500 flex-shrink-0 mt-1.5" />
                                )}
                              </div>
                            ))
                          )}
                        </div>
                        <div className="px-4 py-2 border-t border-white/5 bg-white/[0.02]">
                          <button
                            onClick={() => openNotificationsPage()}
                            className="w-full text-left text-xs text-brand-400 hover:text-brand-300 transition-colors"
                          >
                            View all notifications
                          </button>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>

                {/* User Menu */}
                <div className="relative">
                  <button
                    onClick={() => { setUserMenuOpen(!userMenuOpen); setNotifOpen(false); }}
                    className="flex items-center gap-2 px-3 py-2 rounded-xl hover:bg-white/5 transition-all"
                  >
                    <div className="w-7 h-7 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white">
                      {(user.full_name || user.username)[0].toUpperCase()}
                    </div>
                    <span className="hidden sm:block text-sm text-white/80 max-w-[100px] truncate">
                      {user.username}
                    </span>
                    <ChevronDown className={cn("w-4 h-4 text-white/40 transition-transform", userMenuOpen && "rotate-180")} />
                  </button>

                  <AnimatePresence>
                    {userMenuOpen && (
                      <motion.div
                        initial={{ opacity: 0, y: 8, scale: 0.96 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 8, scale: 0.96 }}
                        className="absolute right-0 mt-2 w-52 glass-card p-1.5 shadow-2xl"
                        onClick={() => setUserMenuOpen(false)}
                      >
                        <div className="px-3 py-2 border-b border-white/5 mb-1">
                          <p className="text-sm font-medium text-white truncate">{user.full_name || user.username}</p>
                          <p className="text-xs text-white/40 truncate">{user.email}</p>
                        </div>
                        <DropItem icon={User} label="Profile" href="/profile" />
                        <DropItem icon={Library} label="My Library" href="/library" />
                        {user.role === "developer" || user.role === "admin" ? (
                          <DropItem icon={Code2} label="Developer Portal" href="/developer" />
                        ) : null}
                        {user.role === "admin" && (
                          <DropItem icon={Settings} label="Admin Console" href="/admin" />
                        )}
                        {user.role === "user" && (
                          <button
                            onClick={(e) => { e.stopPropagation(); setUpgradeOpen(true); }}
                            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-brand-400 hover:bg-brand-500/10 transition-all"
                          >
                            <Rocket className="w-4 h-4" />
                            Become a Developer
                          </button>
                        )}
                        <div className="border-t border-white/5 mt-1 pt-1">
                          <button
                            onClick={handleLogout}
                            className="w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-red-400 hover:bg-red-500/10 transition-all"
                          >
                            <LogOut className="w-4 h-4" />
                            Logout
                          </button>
                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>
              </>
            ) : (
              <div className="flex items-center gap-2">
                <Link href="/auth/login" className="btn-secondary py-2 px-4 text-sm">
                  Sign In
                </Link>
                <Link href="/auth/register" className="btn-primary py-2 px-4 text-sm">
                  Get Started
                </Link>
              </div>
            )}

            {/* Mobile Menu Toggle */}
            <button
              onClick={() => setMobileOpen(!mobileOpen)}
              className="md:hidden p-2 text-white/60 hover:text-white transition-all"
            >
              {mobileOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Menu */}
      <AnimatePresence>
        {mobileOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="md:hidden bg-[#080812]/95 backdrop-blur-xl border-t border-white/5"
          >
            <div className="px-4 py-4 space-y-1">
              {NAV_LINKS.map((link) => (
                <Link
                  key={link.href}
                  href={link.href}
                  onClick={() => setMobileOpen(false)}
                  className={cn(
                    "block px-4 py-3 rounded-xl text-sm font-medium transition-all",
                    pathname === link.href
                      ? "text-brand-400 bg-brand-500/10"
                      : "text-white/70 hover:text-white hover:bg-white/5"
                  )}
                >
                  {link.label}
                </Link>
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </header>

    {/* Become Developer Upgrade Modal */}
    <AnimatePresence>
      {upgradeOpen && (
        <div className="fixed inset-0 z-[60] flex items-center justify-center p-4">
          <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => setUpgradeOpen(false)} />
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="relative w-full max-w-md bg-[#0e0e1a] border border-white/[0.08] rounded-2xl shadow-2xl overflow-hidden"
          >
            <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.06]">
              <div>
                <h2 className="text-white font-semibold flex items-center gap-2">
                  <Rocket className="w-5 h-5 text-brand-400" /> Become a Developer
                </h2>
                <p className="text-white/40 text-xs mt-0.5">Unlock the power to publish and monetize your AI models</p>
              </div>
              <button onClick={() => setUpgradeOpen(false)} className="p-1.5 rounded-lg hover:bg-white/5 text-white/40 hover:text-white transition-all">
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="p-6 space-y-4">
              <div className="space-y-3">
                {[
                  { icon: Upload, title: "Upload & publish AI models", desc: "Package your model as a Docker image and publish it on the marketplace in minutes." },
                  { icon: DollarSign, title: "Earn revenue from your models", desc: "Set your own price. Earn money every time someone purchases your model." },
                  { icon: TrendingUp, title: "Track downloads & analytics", desc: "Monitor downloads, revenue, and user ratings from your developer dashboard." },
                  { icon: Sparkles, title: "Automatic testing & validation", desc: "Our platform automatically tests your Docker image before approval. Get detailed logs and fix issues fast." },
                  { icon: Users, title: "Reach a global audience", desc: "Your model is visible to users worldwide. Build your reputation in the AI community." },
                ].map((item, i) => (
                  <div key={i} className="flex gap-3">
                    <div className="w-8 h-8 rounded-lg bg-brand-500/10 border border-brand-500/20 flex items-center justify-center flex-shrink-0">
                      <item.icon className="w-4 h-4 text-brand-400" />
                    </div>
                    <div>
                      <p className="text-white text-sm font-medium">{item.title}</p>
                      <p className="text-white/40 text-xs mt-0.5">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
              <div className="flex gap-3 pt-2">
                <button
                  onClick={() => setUpgradeOpen(false)}
                  className="flex-1 px-4 py-2.5 rounded-xl bg-white/5 border border-white/[0.08] text-white/60 hover:text-white text-sm font-medium transition-all"
                >
                  Cancel
                </button>
                <button
                  onClick={handleBecomeDev}
                  disabled={upgrading}
                  className="flex-1 flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 border border-brand-500/30 text-white text-sm font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {upgrading ? (
                    <><Loader2 className="w-4 h-4 animate-spin" /> Upgrading...</>
                  ) : (
                    <><Rocket className="w-4 h-4" /> Upgrade to Developer</>
                  )}
                </button>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
    </>
  );
}

function DropItem({ icon: Icon, label, href }: { icon: any; label: string; href: string }) {
  return (
    <Link
      href={href}
      className="flex items-center gap-2.5 px-3 py-2 rounded-lg text-sm text-white/70 hover:text-white hover:bg-white/5 transition-all"
    >
      <Icon className="w-4 h-4 text-white/40" />
      {label}
    </Link>
  );
}
