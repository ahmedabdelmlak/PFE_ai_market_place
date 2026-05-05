"use client";

import { motion } from "framer-motion";
import { Bot, Play, ShoppingCart, Upload, Code2, Shield, Clock, ArrowRight } from "lucide-react";
import Link from "next/link";

const SECTIONS = [
  {
    icon: Bot,
    title: "Browse & Discover",
    desc: "Explore the marketplace to find AI models. Filter by category, price, or rating. Read model details and see real example inputs/outputs before making a decision.",
    steps: ["Go to Marketplace", "Filter by category or search", "Click any model to see details"],
  },
  {
    icon: Play,
    title: "Test in Sandbox",
    desc: "Every model supports live testing via Docker sandbox. Enter your input on the model detail page and get real output — text, images, audio, CSV, Excel, PDF, and more.",
    steps: ["Open a model's page", "Enter your prompt in the sandbox area", "Click Run Model — wait for the Docker container", "See live output"],
  },
  {
    icon: ShoppingCart,
    title: "Buy or Rent",
    desc: "Purchase models for lifetime access or rent daily/weekly/monthly. Secure payments via Stripe. Free models can be claimed instantly.",
    steps: ["Click Buy or choose a rental period", "Complete payment on Stripe (test card: 4242 4242 4242 4242)", "Model appears in My Library"],
  },
  {
    icon: Upload,
    title: "Sell Your Models (Developers)",
    desc: "Package your AI model as a Docker image, upload it via the Developer Portal. Our platform automatically health-checks your image and lists it for admin approval.",
    steps: ["Become a Developer (profile dropdown)", "Build your Docker image locally", "Upload .tar file with model details", "Wait for automated testing & admin approval"],
  },
  {
    icon: Clock,
    title: "Rental System",
    desc: "Rent models by day, week, or month. Rentals expire automatically. Re-rent anytime from your library. No license keys needed — access is automatic.",
    steps: ["Choose rent period on model page", "Model stays in library until expiry", "Expired rentals show 'Re-rent' or 'Remove'"],
  },
  {
    icon: Shield,
    title: "Security & Limits",
    desc: "Unpurchased models: 3 sandbox runs per day per model. Purchased models: unlimited sandbox access. Coupon codes coming soon.",
    steps: ["Free trial: 3 runs/day/model", "Paid: unlimited access", "Rental: unlimited until expiry"],
  },
];

export default function DocsPage() {
  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        <div className="mb-12">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full glass border border-brand-500/30 text-brand-300 text-xs font-medium mb-4">
            <Bot className="w-3 h-3" />
            Documentation
          </div>
          <h1 className="text-4xl font-bold text-white mb-3">How AI Marketplace Works</h1>
          <p className="text-white/50 max-w-2xl">
            Everything you need to know about discovering, testing, buying, and selling AI models on our platform.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-12">
          {SECTIONS.map((s, i) => (
            <motion.div
              key={s.title}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.08 }}
              className="glass-card p-6"
            >
              <div className="flex items-center gap-3 mb-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-500/20 to-purple-500/20 border border-brand-500/20 flex items-center justify-center">
                  <s.icon className="w-5 h-5 text-brand-400" />
                </div>
                <h3 className="text-white font-semibold">{s.title}</h3>
              </div>
              <p className="text-white/50 text-sm mb-4 leading-relaxed">{s.desc}</p>
              <div className="space-y-1.5">
                {s.steps.map((step, j) => (
                  <div key={j} className="flex items-center gap-2 text-xs text-white/40">
                    <span className="w-4 h-4 rounded-full bg-brand-500/10 text-brand-400 flex items-center justify-center text-[10px] font-bold">{j + 1}</span>
                    {step}
                  </div>
                ))}
              </div>
            </motion.div>
          ))}
        </div>

        <div className="text-center">
          <Code2 className="w-10 h-10 text-white/10 mx-auto mb-3" />
          <p className="text-white/30 text-sm">For API integration details, visit any model page and check the Docs tab.</p>
          <div className="flex items-center justify-center gap-3 mt-4">
            <Link href="/marketplace" className="btn-primary py-2 px-4 text-sm">
              Browse models
              <ArrowRight className="w-4 h-4" />
            </Link>
            <Link href="/library" className="btn-outline py-2 px-4 text-sm">
              Your Library
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
