"use client";

import { useEffect, useState } from "react";
import { notFound, useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  Star, Download, ArrowLeft, Play, ShoppingCart,
  CheckCircle2, Code2, Tag, Globe, Lock, Cpu, Users
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelParam } from "@/types";
import { formatPrice, formatNumber, getCategoryColor, getCategoryIcon, formatDate, cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/components/ui/Toaster";
import Link from "next/link";

export default function ModelDetailPage({ params }: { params: { slug: string } }) {
  const router = useRouter();
  const { user } = useAuthStore();
  const [model, setModel] = useState<AIModel | null>(null);
  const [loading, setLoading] = useState(true);
  const [sandboxPrompt, setSandboxPrompt] = useState("");
  const [sandboxResult, setSandboxResult] = useState<{
    output_type: string; content: string; mime_type: string;
    filename: string | null; latency_ms: number;
  } | null>(null);
  const [sandboxLoading, setSandboxLoading] = useState(false);
  const [sandboxParams, setSandboxParams] = useState<Record<string, any>>({});
  const [purchasing, setPurchasing] = useState(false);
  const [activeTab, setActiveTab] = useState<"overview" | "docs" | "examples">("overview");

  useEffect(() => {
    api.get(`/models/${params.slug}`)
      .then((r) => {
        setModel(r.data);
        // Initialize sandbox params with defaults
        const defaults: Record<string, any> = {};
        (r.data.model_params || []).forEach((p: ModelParam) => {
          defaults[p.name] = p.default ?? (p.type === "boolean" ? false : p.type === "number" ? (p.min ?? 0) : "");
        });
        setSandboxParams(defaults);
      })
      .catch(() => setModel(null))
      .finally(() => setLoading(false));
    // Load auth from storage
    useAuthStore.getState().loadFromStorage();
  }, [params.slug]);

  const runSandbox = async () => {
    if (!user) { router.push("/auth/login"); return; }
    if (!sandboxPrompt.trim()) return;
    setSandboxLoading(true);
    setSandboxResult(null);
    try {
      const { data } = await api.post(`/models/${model!.id}/sandbox`, { prompt: sandboxPrompt, params: sandboxParams }, { timeout: 300000 });
      setSandboxResult(data);
    } catch (e: any) {
      const detail = e.response?.data?.detail || "Sandbox error";
      toast(detail, "error");
      setSandboxResult({ output_type: "error", content: detail, mime_type: "text/plain", filename: null, latency_ms: 0 });
    } finally {
      setSandboxLoading(false);
    }
  };

  const handlePurchase = async () => {
    if (!user) { router.push("/auth/login"); return; }
    setPurchasing(true);
    try {
      const { data } = await api.post("/payments/purchase", { model_id: model!.id });
      router.push(`/purchase-success?model=${encodeURIComponent(model!.name)}&key=${encodeURIComponent(data.license_key || "")}`);
    } catch (e: any) {
      toast(e.response?.data?.detail || "Purchase failed", "error");
    } finally {
      setPurchasing(false);
    }
  };

  if (loading) {
    return (
      <div className="pt-24 pb-20 max-w-7xl mx-auto px-4 animate-pulse">
        <div className="h-10 bg-white/5 rounded-xl w-1/3 mb-8" />
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <div className="lg:col-span-2 space-y-4">
            <div className="h-64 bg-white/5 rounded-2xl" />
            <div className="h-40 bg-white/5 rounded-2xl" />
          </div>
          <div className="h-96 bg-white/5 rounded-2xl" />
        </div>
      </div>
    );
  }

  if (!model) return notFound();

  const tabs = ["overview", "docs", "examples"] as const;

  return (
    <div className="pt-24 pb-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        {/* Back */}
        <Link href="/marketplace" className="inline-flex items-center gap-2 text-white/40 hover:text-white text-sm mb-8 transition-colors">
          <ArrowLeft className="w-4 h-4" />
          Back to Marketplace
        </Link>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* ─── Main Content ─── */}
          <div className="lg:col-span-2 space-y-6">
            {/* Header */}
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-8">
              <div className="flex items-start gap-5">
                <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-brand-600/30 to-purple-600/30 flex items-center justify-center text-4xl flex-shrink-0">
                  {getCategoryIcon(model.category)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center flex-wrap gap-2 mb-2">
                    <span className={cn("badge border", getCategoryColor(model.category))}>
                      {model.category.toUpperCase()}
                    </span>
                    {model.is_featured && <span className="badge-brand">⭐ Featured</span>}
                    <span className="badge-gray">v{model.version}</span>
                  </div>
                  <h1 className="text-3xl font-bold text-white mb-2">{model.name}</h1>
                  <p className="text-white/60 leading-relaxed">{model.short_description}</p>

                  <div className="flex items-center flex-wrap gap-4 mt-4 text-sm text-white/40">
                    <span className="flex items-center gap-1.5">
                      <Star className="w-4 h-4 text-amber-400 fill-amber-400" />
                      <strong className="text-white">{model.average_rating.toFixed(1)}</strong>
                      ({formatNumber(model.rating_count)} reviews)
                    </span>
                    <span className="flex items-center gap-1.5">
                      <Download className="w-4 h-4" />
                      {formatNumber(model.total_downloads)} downloads
                    </span>
                    <span className="flex items-center gap-1.5">
                      <Users className="w-4 h-4" />
                      by {model.developer.username}
                    </span>
                  </div>
                </div>
              </div>

              {/* Tags */}
              {model.tags.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-5 pt-5 border-t border-white/5">
                  <Tag className="w-4 h-4 text-white/30 mt-0.5" />
                  {model.tags.map((t) => (
                    <span key={t} className="text-xs px-2.5 py-1 rounded-full bg-white/5 text-white/50 border border-white/10">
                      {t}
                    </span>
                  ))}
                </div>
              )}
            </motion.div>

            {/* Tabs */}
            <div className="flex gap-1 p-1 rounded-xl bg-white/5 border border-white/10 w-fit">
              {tabs.map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={cn(
                    "px-4 py-2 rounded-lg capitalize text-sm font-medium transition-all",
                    activeTab === tab ? "bg-brand-600 text-white" : "text-white/50 hover:text-white"
                  )}
                >
                  {tab}
                </button>
              ))}
            </div>

            {/* Tab Content */}
            <motion.div
              key={activeTab}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="glass-card p-8"
            >
              {activeTab === "overview" && (
                <div className="prose prose-invert max-w-none">
                  <h3 className="text-white font-semibold mb-4">Description</h3>
                  <p className="text-white/60 leading-relaxed whitespace-pre-wrap">
                    {model.description || model.short_description}
                  </p>

                  {model.tech_stack.length > 0 && (
                    <div className="mt-6">
                      <h3 className="text-white font-semibold mb-3">Tech Stack</h3>
                      <div className="flex flex-wrap gap-2">
                        {model.tech_stack.map((t) => (
                          <span key={t} className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 text-white/60 text-sm border border-white/10">
                            <Cpu className="w-3.5 h-3.5 text-brand-400" />
                            {t}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {activeTab === "docs" && (
                <div>
                  <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                    <Code2 className="w-5 h-5 text-brand-400" />
                    API Integration
                  </h3>
                  <div className="rounded-xl overflow-hidden bg-black/40 border border-white/10">
                    <div className="px-4 py-2 bg-white/5 border-b border-white/10 flex items-center gap-2">
                      <div className="w-3 h-3 rounded-full bg-red-500" />
                      <div className="w-3 h-3 rounded-full bg-yellow-500" />
                      <div className="w-3 h-3 rounded-full bg-green-500" />
                      <span className="ml-2 text-xs text-white/30 font-mono">curl</span>
                    </div>
                    <pre className="p-5 text-sm font-mono text-green-300 overflow-x-auto">
{`curl -X POST https://api.aimarket.dev/models/${model.slug}/infer \\
  -H "Authorization: Bearer YOUR_LICENSE_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{"prompt": "Your input here"}'`}
                    </pre>
                  </div>
                  <p className="text-white/40 text-sm mt-4">
                    License type: <span className="text-white/60">{model.license_type}</span>
                    {" · "}
                    Free trial: <span className="text-white/60">{model.free_trial_limit} requests</span>
                  </p>
                </div>
              )}

              {activeTab === "examples" && (
                <div className="space-y-4">
                  <h3 className="text-white font-semibold mb-4">Example I/O</h3>
                  {model.example_input && (
                    <div>
                      <p className="text-white/40 text-xs mb-2 uppercase tracking-wider">Input</p>
                      <div className="p-4 rounded-xl bg-white/5 border border-white/10 font-mono text-sm text-white/70">
                        {model.example_input}
                      </div>
                    </div>
                  )}
                  {model.example_output && (
                    <div>
                      <p className="text-white/40 text-xs mb-2 uppercase tracking-wider">Output</p>
                      <div className="p-4 rounded-xl bg-brand-500/10 border border-brand-500/20 font-mono text-sm text-brand-200">
                        {model.example_output}
                      </div>
                    </div>
                  )}
                  {!model.example_input && !model.example_output && (
                    <p className="text-white/30">No examples provided yet.</p>
                  )}
                </div>
              )}
            </motion.div>

            {/* Sandbox */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="glass-card p-8"
            >
              <h3 className="text-white font-semibold mb-4 flex items-center gap-2">
                <Play className="w-5 h-5 text-brand-400" />
                Live Sandbox
                <span className="badge-brand ml-auto">{model.free_trial_limit} free trials</span>
              </h3>
              {/* Model Parameters */}
              {(model.model_params?.length ?? 0) > 0 && (
                <div className="mb-4 rounded-xl bg-white/[0.03] border border-white/[0.06] p-4">
                  <h4 className="text-white/60 text-xs uppercase tracking-wider font-medium mb-3">Model Settings</h4>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    {model.model_params.map((param: ModelParam) => (
                      <div key={param.name}>
                        <label className="text-white/50 text-xs font-medium mb-1 block">{param.label}</label>
                        {param.description && <p className="text-white/30 text-[11px] mb-1">{param.description}</p>}
                        {param.type === "select" && (
                          <select
                            value={sandboxParams[param.name] ?? param.default ?? ""}
                            onChange={(e) => setSandboxParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                            className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-brand-500/30 appearance-none"
                          >
                            {(param.options || []).map((opt) => (
                              <option key={opt.value} value={opt.value} className="bg-[#0e0e1a] text-white">{opt.label}</option>
                            ))}
                          </select>
                        )}
                        {param.type === "number" && (
                          <input type="number" value={sandboxParams[param.name] ?? param.default ?? 0} min={param.min} max={param.max} step={param.step ?? 1}
                            onChange={(e) => setSandboxParams((prev) => ({ ...prev, [param.name]: parseFloat(e.target.value) }))}
                            className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-brand-500/30" />
                        )}
                        {param.type === "text" && (
                          <input type="text" value={sandboxParams[param.name] ?? param.default ?? ""}
                            onChange={(e) => setSandboxParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                            className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-brand-500/30" />
                        )}
                        {param.type === "boolean" && (
                          <label className="flex items-center gap-2 cursor-pointer">
                            <input type="checkbox" checked={!!sandboxParams[param.name]}
                              onChange={(e) => setSandboxParams((prev) => ({ ...prev, [param.name]: e.target.checked }))}
                              className="w-4 h-4 rounded border-white/20 bg-white/5 text-brand-500" />
                            <span className="text-white/60 text-sm">{sandboxParams[param.name] ? "Enabled" : "Disabled"}</span>
                          </label>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <textarea
                value={sandboxPrompt}
                onChange={(e) => setSandboxPrompt(e.target.value)}
                placeholder="Enter your prompt or test input..."
                rows={4}
                className="input font-mono text-sm resize-none mb-3"
              />
              <button
                onClick={runSandbox}
                disabled={sandboxLoading || !sandboxPrompt.trim()}
                className="btn-primary"
              >
                {sandboxLoading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                    Running...
                  </>
                ) : (
                  <>
                    <Play className="w-4 h-4" />
                    Run Model
                  </>
                )}
              </button>

              {sandboxResult && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="mt-4 p-4 rounded-xl bg-brand-500/10 border border-brand-500/20"
                >
                  <div className="flex items-center justify-between mb-3">
                    <p className="text-xs text-brand-400 uppercase tracking-wider">Output</p>
                    {sandboxResult.latency_ms > 0 && (
                      <span className="text-xs text-white/30">{(sandboxResult.latency_ms / 1000).toFixed(1)}s</span>
                    )}
                  </div>
                  {sandboxResult.output_type === "error" && (
                    <pre className="text-red-400 text-sm font-mono whitespace-pre-wrap">{sandboxResult.content}</pre>
                  )}
                  {sandboxResult.output_type === "text" && (
                    <pre className="font-mono text-sm text-brand-100 whitespace-pre-wrap">{sandboxResult.content}</pre>
                  )}
                  {sandboxResult.output_type === "audio" && (
                    <audio key={sandboxResult.content.slice(-16)} controls
                      src={`data:${sandboxResult.mime_type};base64,${sandboxResult.content}`}
                      className="w-full mt-1" />
                  )}
                  {sandboxResult.output_type === "image" && (
                    <img key={sandboxResult.content.slice(-16)}
                      src={`data:${sandboxResult.mime_type};base64,${sandboxResult.content}`}
                      alt="model output" className="max-w-full rounded-lg mt-1" />
                  )}
                  {sandboxResult.output_type === "video" && (
                    <video key={sandboxResult.content.slice(-16)} controls
                      src={`data:${sandboxResult.mime_type};base64,${sandboxResult.content}`}
                      className="w-full rounded-lg mt-1" />
                  )}
                  {(sandboxResult.output_type === "pdf" || sandboxResult.output_type === "excel") && (
                    <button
                      onClick={() => {
                        const b = atob(sandboxResult.content);
                        const ab = new ArrayBuffer(b.length);
                        const ia = new Uint8Array(ab);
                        for (let i = 0; i < b.length; i++) ia[i] = b.charCodeAt(i);
                        const blob = new Blob([ab], { type: sandboxResult.mime_type });
                        const url = URL.createObjectURL(blob);
                        const a = document.createElement("a");
                        a.href = url; a.download = sandboxResult.filename || `output.${sandboxResult.output_type}`;
                        a.click(); URL.revokeObjectURL(url);
                      }}
                      className="flex items-center gap-2 px-4 py-2 rounded-lg bg-brand-600/20 border border-brand-500/30 text-brand-300 text-sm hover:bg-brand-600/30 transition-all"
                    >
                      Download {sandboxResult.filename || `output.${sandboxResult.output_type}`}
                    </button>
                  )}
                </motion.div>
              )}
            </motion.div>
          </div>

          {/* ─── Sidebar ─── */}
          <div className="space-y-5">
            {/* Purchase Card */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="glass-card p-6 sticky top-24"
            >
              <div className="text-center mb-6">
                <div className={cn(
                  "text-4xl font-bold mb-1",
                  model.price === 0 ? "text-emerald-400" : "text-white"
                )}>
                  {formatPrice(model.price)}
                </div>
                {model.price > 0 && <p className="text-white/40 text-sm">One-time purchase</p>}
                {model.price === 0 && <p className="text-emerald-400/60 text-sm">Forever free</p>}
              </div>

              <div className="space-y-3 mb-6">
                {[
                  { icon: CheckCircle2, text: "Lifetime license" },
                  { icon: CheckCircle2, text: "API access included" },
                  { icon: CheckCircle2, text: `${model.free_trial_limit} free sandbox trials` },
                  { icon: CheckCircle2, text: "Commercial use allowed" },
                  { icon: Lock, text: "Secure license key" },
                ].map((item, i) => (
                  <div key={i} className="flex items-center gap-2.5 text-sm text-white/60">
                    <item.icon className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                    {item.text}
                  </div>
                ))}
              </div>

              <button
                onClick={handlePurchase}
                disabled={purchasing}
                className="btn-primary w-full justify-center py-3.5"
              >
                {purchasing ? (
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    <ShoppingCart className="w-5 h-5" />
                    {model.price === 0 ? "Get for Free" : `Buy for ${formatPrice(model.price)}`}
                  </>
                )}
              </button>

              {!user && (
                <p className="text-center text-white/30 text-xs mt-3">
                  <Link href="/auth/login" className="text-brand-400 hover:underline">Sign in</Link>
                  {" "}to purchase
                </p>
              )}
            </motion.div>

            {/* Developer Info */}
            <div className="glass-card p-5">
              <h4 className="text-white/60 text-xs uppercase tracking-wider mb-3">Developer</h4>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-sm font-bold text-white">
                  {model.developer.username[0].toUpperCase()}
                </div>
                <div>
                  <p className="text-white font-medium">{model.developer.username}</p>
                  {model.developer.full_name && (
                    <p className="text-white/40 text-sm">{model.developer.full_name}</p>
                  )}
                </div>
              </div>
            </div>

            {/* Model Info */}
            <div className="glass-card p-5">
              <h4 className="text-white/60 text-xs uppercase tracking-wider mb-4">Model Info</h4>
              <div className="space-y-3 text-sm">
                {[
                  { label: "Version", value: model.version },
                  { label: "Category", value: model.category.toUpperCase() },
                  { label: "License", value: model.license_type },
                  { label: "Created", value: formatDate(model.created_at) },
                ].map((item) => (
                  <div key={item.label} className="flex items-center justify-between">
                    <span className="text-white/40">{item.label}</span>
                    <span className="text-white/80">{item.value}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
