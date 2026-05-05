"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { motion } from "framer-motion";
import {
  ArrowRight, Zap, Shield, Globe, Star,
  TrendingUp, Users, Code2, Bot, Sparkles, Flame
} from "lucide-react";
import api from "@/lib/api";
import { AIModel } from "@/types";
import ModelCard from "@/components/ModelCard";
import { formatNumber } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";

const STATS = [
  { label: "AI Models", value: "500+", icon: Bot },
  { label: "Developers", value: "2,400+", icon: Code2 },
  { label: "Active Users", value: "18K+", icon: Users },
  { label: "API Calls/day", value: "1.2M+", icon: TrendingUp },
];

const FEATURES = [
  {
    icon: Zap,
    title: "Instant Sandbox",
    desc: "Test any model before buying. Upload prompts, files, or images and get real results instantly.",
    color: "from-amber-500 to-orange-600",
  },
  {
    icon: Shield,
    title: "Secure Licensing",
    desc: "Every purchase generates a signed license key. Enterprise-grade security for every transaction.",
    color: "from-emerald-500 to-teal-600",
  },
  {
    icon: Globe,
    title: "Global API Access",
    desc: "Integrate any model into your stack via standardized REST APIs with sub-100ms latency.",
    color: "from-blue-500 to-cyan-600",
  },
  {
    icon: Code2,
    title: "Developer Portal",
    desc: "Upload, version, and monetize your AI models with detailed analytics and revenue tracking.",
    color: "from-purple-500 to-pink-600",
  },
];

const CATEGORIES = [
  { name: "NLP", emoji: "💬", count: 142, color: "from-blue-500/20 to-blue-600/5 border-blue-500/20" },
  { name: "Vision", emoji: "👁️", count: 98, color: "from-purple-500/20 to-purple-600/5 border-purple-500/20" },
  { name: "Code", emoji: "💻", count: 76, color: "from-amber-500/20 to-amber-600/5 border-amber-500/20" },
  { name: "Audio", emoji: "🎵", count: 54, color: "from-green-500/20 to-green-600/5 border-green-500/20" },
  { name: "Multimodal", emoji: "🔮", count: 43, color: "from-pink-500/20 to-pink-600/5 border-pink-500/20" },
  { name: "Data", emoji: "📊", count: 87, color: "from-cyan-500/20 to-cyan-600/5 border-cyan-500/20" },
];

export default function HomePage() {
  const { user, loadFromStorage } = useAuthStore();
  const [featured, setFeatured] = useState<AIModel[]>([]);
  const [trending, setTrending] = useState<AIModel[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFromStorage();
    Promise.all([
      api.get("/models/featured"),
      api.get("/models/trending"),
    ])
      .then(([featuredRes, trendingRes]) => {
        setFeatured(featuredRes.data);
        setTrending(trendingRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <div className="pt-16 overflow-hidden">
      {/* ─── Hero ─────────────────────────────────────────── */}
      <section className="relative min-h-[90vh] flex items-center">
        {/* Background effects */}
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-brand-600/10 rounded-full blur-[120px]" />
          <div className="absolute top-20 right-20 w-64 h-64 bg-purple-600/10 rounded-full blur-[80px]" />
          <div className="absolute bottom-20 left-20 w-64 h-64 bg-blue-600/10 rounded-full blur-[80px]" />
          {/* Grid */}
          <div
            className="absolute inset-0 opacity-[0.03]"
            style={{
              backgroundImage: "linear-gradient(#6366f1 1px, transparent 1px), linear-gradient(90deg, #6366f1 1px, transparent 1px)",
              backgroundSize: "60px 60px",
            }}
          />
        </div>

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 py-20 text-center">
          {/* Badge */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full glass border border-brand-500/30 text-brand-300 text-sm font-medium mb-8"
          >
            <Sparkles className="w-3.5 h-3.5" />
            The #1 AI Model Marketplace
            <ArrowRight className="w-3.5 h-3.5" />
          </motion.div>

          {/* Headline */}
          <motion.h1
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="text-5xl sm:text-6xl md:text-7xl font-bold text-white mb-6 leading-[1.08] tracking-tight"
          >
            Discover & Deploy
            <br />
            <span className="gradient-text">AI Models</span>
            <br />
            at Scale
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="text-xl text-white/50 mb-10 max-w-2xl mx-auto leading-relaxed"
          >
            Browse hundreds of production-ready AI models. Test them for free in our sandbox,
            then purchase a license and integrate in minutes.
          </motion.p>

          {/* CTA */}
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            <Link href="/marketplace" className="btn-primary px-8 py-4 text-base rounded-2xl shadow-lg shadow-brand-600/30">
              <Bot className="w-5 h-5" />
              Explore Models
              <ArrowRight className="w-5 h-5" />
            </Link>
            <Link href={user ? "/developer" : "/auth/register"} className="btn-secondary px-8 py-4 text-base rounded-2xl">
              <Code2 className="w-5 h-5" />
              Sell Your Model
            </Link>
          </motion.div>

          {/* Trust strip */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.5 }}
            className="flex items-center justify-center gap-6 mt-12 text-white/30 text-sm"
          >
          </motion.div>
        </div>
      </section>

      {/* ─── Stats ────────────────────────────────────────── */}
      <section className="relative py-16 border-y border-white/5">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {STATS.map((stat, i) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                className="glass-card p-6 text-center"
              >
                <stat.icon className="w-6 h-6 text-brand-400 mx-auto mb-3" />
                <div className="text-3xl font-bold text-white mb-1">{stat.value}</div>
                <div className="text-white/40 text-sm">{stat.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── Featured Models ──────────────────────────────── */}
      {!loading && featured.length > 0 && (
        <section className="py-20">
          <div className="max-w-7xl mx-auto px-4 sm:px-6">
            <div className="flex items-center justify-between mb-10">
              <div>
                <h2 className="section-title">Featured Models</h2>
                <p className="text-white/40 mt-2">Hand-picked by our team for quality and performance</p>
              </div>
              <Link href="/marketplace?featured=true" className="btn-outline py-2 px-4 text-sm">
                View all
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {featured.map((model) => (
                <ModelCard key={model.id} model={model} featured />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ─── Trending This Week ─────────────────────────────── */}
      {!loading && trending.length > 0 && (
        <section className="py-20 bg-gradient-to-b from-brand-950/20 to-transparent">
          <div className="max-w-7xl mx-auto px-4 sm:px-6">
            <div className="flex items-center justify-between mb-10">
              <div>
                <h2 className="section-title flex items-center gap-3">
                  <Flame className="w-7 h-7 text-orange-400" />
                  Top Buys This Week
                </h2>
                <p className="text-white/40 mt-2">Most purchased models in the last 7 days</p>
              </div>
              <Link href="/marketplace" className="btn-outline py-2 px-4 text-sm">
                Browse all
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
              {trending.map((model) => (
                <ModelCard key={model.id} model={model} />
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ─── Categories ───────────────────────────────────── */}
      <section className="py-20 bg-gradient-to-b from-transparent to-brand-950/20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-12">
            <h2 className="section-title">Browse by Category</h2>
            <p className="section-subtitle">From language to vision, find the right model for your use case</p>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
            {CATEGORIES.map((cat, i) => (
              <motion.div
                key={cat.name}
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.05 }}
              >
                <Link
                  href={`/marketplace?category=${cat.name.toLowerCase()}`}
                  className={`block p-5 rounded-2xl border bg-gradient-to-br ${cat.color} hover:scale-105 transition-all duration-200 text-center group`}
                >
                  <div className="text-3xl mb-2">{cat.emoji}</div>
                  <div className="text-white font-semibold text-sm">{cat.name}</div>
                  <div className="text-white/40 text-xs mt-0.5">{cat.count} models</div>
                </Link>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── Features ─────────────────────────────────────── */}
      <section className="py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6">
          <div className="text-center mb-14">
            <h2 className="section-title">Everything you need</h2>
            <p className="section-subtitle">
              From discovery to deployment, we handle everything so you can focus on building.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {FEATURES.map((f, i) => (
              <motion.div
                key={f.title}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ delay: i * 0.1 }}
                className="glass-card p-8 group hover:border-white/15 transition-all duration-300"
              >
                <div className={`w-12 h-12 rounded-2xl bg-gradient-to-br ${f.color} flex items-center justify-center mb-5 shadow-lg group-hover:scale-110 transition-transform`}>
                  <f.icon className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-xl font-semibold text-white mb-3">{f.title}</h3>
                <p className="text-white/50 leading-relaxed">{f.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* ─── CTA Banner ───────────────────────────────────── */}
      <section className="py-20">
        <div className="max-w-5xl mx-auto px-4 sm:px-6">
          <div className="relative glass-card p-12 text-center overflow-hidden">
            <div className="absolute inset-0 bg-gradient-to-br from-brand-600/20 to-purple-600/10 pointer-events-none" />
            <div className="absolute -top-20 -right-20 w-64 h-64 bg-brand-600/20 rounded-full blur-[60px]" />
            <div className="relative">
              <h2 className="text-4xl font-bold text-white mb-4">
                Ready to build with AI?
              </h2>
              <p className="text-white/50 text-lg mb-8 max-w-xl mx-auto">
                Join thousands of developers and companies already using AI Marketplace.
              </p>
              <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
                <Link href="/auth/register" className="btn-primary px-8 py-4 text-base rounded-2xl">
                  Start for Free
                  <ArrowRight className="w-5 h-5" />
                </Link>
                <Link href="/marketplace" className="btn-secondary px-8 py-4 text-base rounded-2xl">
                  Browse Models
                </Link>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
