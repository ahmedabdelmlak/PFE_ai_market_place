"use client";

import { motion } from "framer-motion";
import {
  Download, Monitor, Shield, Cpu, HardDrive,
  CheckCircle2, ArrowRight, ExternalLink,
} from "lucide-react";
import Link from "next/link";

const FEATURES = [
  {
    icon: Cpu,
    title: "Run Models Locally",
    desc: "Execute AI models on your own hardware with full privacy — no data leaves your machine.",
  },
  {
    icon: HardDrive,
    title: "One-Click Download",
    desc: "Download purchased models instantly. No manual Docker setup — the app handles everything.",
  },
  {
    icon: Shield,
    title: "Secure & Sandboxed",
    desc: "Models run inside isolated Docker containers, keeping your system safe.",
  },
];

const REQUIREMENTS = [
  "Windows 10 or later (64-bit)",
  "Docker Desktop installed and running",
  "4 GB RAM minimum (8 GB+ recommended)",
  "2 GB free disk space + model storage",
];

export default function DownloadPage() {
  return (
    <div className="pt-24 pb-20 min-h-screen">
      {/* Background effects */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-[700px] h-[500px] bg-brand-600/8 rounded-full blur-[140px]" />
        <div className="absolute bottom-1/4 right-1/4 w-80 h-80 bg-purple-600/6 rounded-full blur-[100px]" />
      </div>

      <div className="container-wide relative">
        {/* Hero */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center max-w-2xl mx-auto mb-16"
        >
          <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-400 text-sm font-medium mb-6">
            <Monitor className="w-4 h-4" />
            Desktop App for Windows
          </div>

          <h1 className="text-4xl md:text-5xl font-bold text-white mb-4 leading-tight">
            Run AI Models on{" "}
            <span className="bg-gradient-to-r from-brand-400 to-purple-400 bg-clip-text text-transparent">
              Your Machine
            </span>
          </h1>

          <p className="text-white/50 text-lg max-w-lg mx-auto mb-8">
            Download the AI Market desktop app to install, manage, and run your purchased AI models locally with Docker.
          </p>

          {/* Download button */}
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.3, type: "spring", damping: 20 }}
          >
            <a
              href="/downloads/AIMarket-Setup.exe"
              className="inline-flex items-center gap-3 px-8 py-4 rounded-2xl bg-gradient-to-r from-brand-600 to-brand-500 hover:from-brand-500 hover:to-brand-400 text-white font-bold text-lg shadow-lg shadow-brand-600/25 hover:shadow-brand-500/35 transition-all duration-300 hover:-translate-y-0.5"
            >
              <Download className="w-6 h-6" />
              Download for Windows
            </a>
            <p className="text-white/25 text-sm mt-3">
              v1.2.0 · Windows 10+ · ~25 MB · Requires Docker Desktop
            </p>
          </motion.div>
        </motion.div>

        {/* Features grid */}
        <div className="grid md:grid-cols-3 gap-6 max-w-4xl mx-auto mb-16">
          {FEATURES.map((feat, i) => (
            <motion.div
              key={feat.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 + i * 0.1 }}
              className="glass-card p-6 text-center"
            >
              <div className="w-12 h-12 rounded-xl bg-brand-500/10 border border-brand-500/20 flex items-center justify-center mx-auto mb-4">
                <feat.icon className="w-6 h-6 text-brand-400" />
              </div>
              <h3 className="text-white font-semibold text-lg mb-2">{feat.title}</h3>
              <p className="text-white/40 text-sm leading-relaxed">{feat.desc}</p>
            </motion.div>
          ))}
        </div>

        {/* How it works + Requirements */}
        <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto mb-16">
          {/* How it works */}
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.5 }}
            className="glass-card p-8"
          >
            <h2 className="text-xl font-bold text-white mb-6">How It Works</h2>
            <div className="space-y-5">
              {[
                { step: "1", text: "Download and install the app" },
                { step: "2", text: "Sign in with your AI Market account" },
                { step: "3", text: "Download your purchased models" },
                { step: "4", text: "Run models locally — provide input, get output" },
              ].map((item) => (
                <div key={item.step} className="flex items-start gap-4">
                  <div className="w-8 h-8 rounded-full bg-brand-500/15 border border-brand-500/25 flex items-center justify-center flex-shrink-0">
                    <span className="text-brand-400 text-sm font-bold">{item.step}</span>
                  </div>
                  <p className="text-white/60 text-sm pt-1">{item.text}</p>
                </div>
              ))}
            </div>
          </motion.div>

          {/* System Requirements */}
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.6 }}
            className="glass-card p-8"
          >
            <h2 className="text-xl font-bold text-white mb-6">System Requirements</h2>
            <ul className="space-y-3">
              {REQUIREMENTS.map((req) => (
                <li key={req} className="flex items-start gap-3">
                  <CheckCircle2 className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
                  <span className="text-white/60 text-sm">{req}</span>
                </li>
              ))}
            </ul>
            <div className="mt-6 p-4 rounded-xl bg-amber-500/5 border border-amber-500/15">
              <p className="text-amber-400/80 text-xs leading-relaxed">
                <strong>Note:</strong> Docker Desktop must be running before launching the app. Models with GPU support require NVIDIA drivers and Docker GPU passthrough.
              </p>
            </div>
          </motion.div>
        </div>

        {/* Docker CTA */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.7 }}
          className="glass-card p-8 max-w-2xl mx-auto text-center mb-12"
        >
          <h3 className="text-white font-semibold text-lg mb-2">Need Docker Desktop?</h3>
          <p className="text-white/40 text-sm mb-5">
            Docker Desktop is required to run AI models locally. It&apos;s free for personal use.
          </p>
          <a
            href="https://www.docker.com/products/docker-desktop/"
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-white/5 border border-white/10 text-white/70 hover:text-white hover:border-white/20 transition-all text-sm font-medium"
          >
            <ExternalLink className="w-4 h-4" />
            Download Docker Desktop
          </a>
        </motion.div>

        {/* Bottom CTA */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.8 }}
          className="text-center"
        >
          <p className="text-white/30 text-sm mb-3">Don&apos;t have any models yet?</p>
          <Link
            href="/marketplace"
            className="inline-flex items-center gap-2 text-brand-400 hover:text-brand-300 font-medium text-sm transition-colors"
          >
            Explore the Marketplace
            <ArrowRight className="w-4 h-4" />
          </Link>
        </motion.div>
      </div>
    </div>
  );
}
