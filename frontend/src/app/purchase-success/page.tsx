"use client";

import { useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { CheckCircle2, Download, Copy, CheckCheck, ArrowRight, Monitor } from "lucide-react";
import Link from "next/link";
import { useState, Suspense } from "react";
import { toast } from "@/components/ui/Toaster";

function PurchaseSuccessContent() {
  const params = useSearchParams();
  const modelName = params.get("model") || "AI Model";
  const licenseKey = params.get("key") || "";
  const [copied, setCopied] = useState(false);

  const copyKey = async () => {
    if (!licenseKey) return;
    await navigator.clipboard.writeText(licenseKey);
    setCopied(true);
    toast("License key copied!", "success");
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="pt-24 pb-20 min-h-screen flex items-center justify-center">
      {/* Background */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/3 left-1/2 -translate-x-1/2 w-[600px] h-[400px] bg-emerald-600/10 rounded-full blur-[120px]" />
        <div className="absolute top-1/4 right-1/4 w-64 h-64 bg-brand-600/10 rounded-full blur-[80px]" />
      </div>

      <div className="max-w-lg mx-auto px-4 relative">
        <motion.div
          initial={{ opacity: 0, scale: 0.9, y: 30 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ type: "spring", damping: 20 }}
          className="glass-card p-10 text-center"
        >
          {/* Animated checkmark */}
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.2, type: "spring", damping: 12 }}
            className="w-20 h-20 rounded-full bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center mx-auto mb-6 shadow-lg shadow-emerald-600/30"
          >
            <CheckCircle2 className="w-10 h-10 text-white" />
          </motion.div>

          <motion.h1
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="text-3xl font-bold text-white mb-2"
          >
            Purchase Successful!
          </motion.h1>

          <motion.p
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="text-white/50 mb-6"
          >
            You now own <span className="text-white font-semibold">{modelName}</span>
          </motion.p>

          {/* License Key */}
          {licenseKey && (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
              className="mb-6"
            >
              <p className="text-white/40 text-xs uppercase tracking-wider mb-2">Your License Key</p>
              <div className="flex items-center gap-2 p-3 rounded-xl bg-black/30 border border-white/10">
                <code className="flex-1 text-xs text-emerald-300 font-mono truncate">
                  {licenseKey}
                </code>
                <button onClick={copyKey} className="p-1.5 rounded-lg hover:bg-white/10 text-white/40 hover:text-white transition-all flex-shrink-0">
                  {copied ? <CheckCheck className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
                </button>
              </div>
            </motion.div>
          )}

          {/* Download Desktop App CTA */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
            className="p-5 rounded-2xl bg-gradient-to-br from-brand-600/10 to-purple-600/10 border border-brand-500/20 mb-6"
          >
            <div className="flex items-center justify-center gap-2 mb-2">
              <Monitor className="w-5 h-5 text-brand-400" />
              <h3 className="text-white font-semibold">Run it on your machine</h3>
            </div>
            <p className="text-white/40 text-sm mb-4">
              Download our desktop app to install, manage, and run your AI models locally with one click.
            </p>
            <a
              href="/downloads/AIMarket-Setup.exe"
              className="btn-primary w-full justify-center py-3 rounded-xl"
            >
              <Download className="w-5 h-5" />
              Download Desktop App
            </a>
            <p className="text-white/25 text-xs mt-2">Windows 10+ · Requires Docker Desktop</p>
          </motion.div>

          {/* Nav links */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7 }}
            className="flex flex-col sm:flex-row gap-3"
          >
            <Link href="/dashboard" className="btn-secondary flex-1 justify-center py-3 text-sm">
              My Dashboard
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link href="/marketplace" className="btn-outline flex-1 justify-center py-3 text-sm">
              Browse More Models
            </Link>
          </motion.div>
        </motion.div>
      </div>
    </div>
  );
}

export default function PurchaseSuccessPage() {
  return (
    <Suspense>
      <PurchaseSuccessContent />
    </Suspense>
  );
}
