"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Play, Bot, ChevronDown, Zap, Clock, Hash, Download,
  FileText, Image as ImageIcon, Video, Sheet, FileDown,
  AlertCircle, Loader2, Terminal, Headphones,
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelParam } from "@/types";
import { getCategoryIcon, cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { toast } from "@/components/ui/Toaster";

const SAMPLE_PROMPTS = [
  "Summarize the following text in 3 bullet points...",
  "Translate this sentence to French: Hello, how are you?",
  "Write a Python function to sort a list of dictionaries by a key.",
  "Analyze the sentiment of this review: The product is amazing!",
];

type OutputType = "text" | "image" | "video" | "audio" | "excel" | "pdf" | "error";

interface SandboxResult {
  model: string;
  input: string;
  output_type: OutputType;
  content: string;
  filename: string | null;
  mime_type: string;
  latency_ms: number;
  remaining_free_trials: number | null;
}

const OUTPUT_ICONS: Record<OutputType, JSX.Element> = {
  text: <FileText className="w-4 h-4" />,
  image: <ImageIcon className="w-4 h-4" />,
  video: <Video className="w-4 h-4" />,
  audio: <Headphones className="w-4 h-4" />,
  excel: <Sheet className="w-4 h-4" />,
  pdf: <FileDown className="w-4 h-4" />,
  error: <AlertCircle className="w-4 h-4" />,
};

const OUTPUT_LABELS: Record<OutputType, string> = {
  text: "Text Output",
  image: "Image Output",
  video: "Video Output",
  audio: "Audio Output",
  excel: "Excel File",
  pdf: "PDF Document",
  error: "Error",
};

export default function SandboxPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [models, setModels] = useState<AIModel[]>([]);
  const [selected, setSelected] = useState<AIModel | null>(null);
  const [prompt, setPrompt] = useState("");
  const [params, setParams] = useState<Record<string, any>>({});
  const [result, setResult] = useState<SandboxResult | null>(null);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    loadFromStorage();
    api.get("/models", { params: { limit: 50 } })
      .then((r) => {
        setModels(r.data);
        if (r.data.length > 0) {
          setSelected(r.data[0]);
          initParams(r.data[0]);
        }
      })
      .catch(() => {});
  }, []);

  const initParams = (model: AIModel) => {
    const defaults: Record<string, any> = {};
    (model.model_params || []).forEach((p: ModelParam) => {
      defaults[p.name] = p.default ?? (p.type === "boolean" ? false : p.type === "number" ? (p.min ?? 0) : "");
    });
    setParams(defaults);
  };

  const selectModel = (m: AIModel) => {
    setSelected(m);
    setResult(null);
    initParams(m);
  };

  const runModel = async () => {
    if (!user) { router.push("/auth/login"); return; }
    if (!selected || !prompt.trim()) return;
    setRunning(true);
    setResult(null);
    try {
      const { data } = await api.post(
        `/models/${selected.id}/sandbox`,
        { prompt, params }
      );
      setResult(data);
    } catch (e: any) {
      const detail = e.response?.data?.detail || "Error running model";
      toast(detail, "error");
      setResult({
        model: selected.name,
        input: prompt,
        output_type: "error",
        content: detail,
        filename: null,
        mime_type: "text/plain",
        latency_ms: 0,
        remaining_free_trials: null,
      });
    } finally {
      setRunning(false);
    }
  };

  const downloadFile = () => {
    if (!result || !result.content || result.output_type === "text" || result.output_type === "error") return;
    const byteString = atob(result.content);
    const ab = new ArrayBuffer(byteString.length);
    const ia = new Uint8Array(ab);
    for (let i = 0; i < byteString.length; i++) ia[i] = byteString.charCodeAt(i);
    const blob = new Blob([ab], { type: result.mime_type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = result.filename || `output.${result.output_type}`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        {/* Header */}
        <div className="mb-8">
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full glass border border-brand-500/30 text-brand-300 text-xs font-medium mb-4">
            <Zap className="w-3 h-3" />
            Live Sandbox
          </div>
          <h1 className="text-4xl font-bold text-white mb-2">AI Sandbox</h1>
          <p className="text-white/50">Run any approved model in a real Docker container. Outputs can be text, images, video, or files.</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* ─── Model Selector ─── */}
          <div className="lg:col-span-1">
            <div className="glass-card p-4 sticky top-24">
              <h3 className="text-white/60 text-xs uppercase tracking-wider mb-3 font-medium">
                Select Model
              </h3>
              <div className="space-y-1.5 max-h-[calc(100vh-280px)] overflow-y-auto pr-1">
                {models.map((m) => (
                  <button
                    key={m.id}
                    onClick={() => selectModel(m)}
                    className={cn(
                      "w-full text-left p-3 rounded-xl transition-all text-sm",
                      selected?.id === m.id
                        ? "bg-brand-600/20 border border-brand-500/30 text-brand-300"
                        : "hover:bg-white/5 text-white/60 hover:text-white border border-transparent"
                    )}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <span>{getCategoryIcon(m.category)}</span>
                      <span className="font-medium truncate flex-1">{m.name}</span>
                    </div>
                    <div className="text-xs opacity-60 ml-6">
                      {m.free_trial_limit} free trials
                    </div>
                  </button>
                ))}
                {models.length === 0 && (
                  <p className="text-white/30 text-sm text-center py-4">No models available</p>
                )}
              </div>
            </div>
          </div>

          {/* ─── Sandbox Area ─── */}
          <div className="lg:col-span-3 space-y-5">
            {/* Selected Model Info */}
            {selected && (
              <motion.div
                key={selected.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className="glass-card p-5 flex items-center gap-4"
              >
                <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand-600/30 to-purple-600/30 flex items-center justify-center text-2xl flex-shrink-0">
                  {getCategoryIcon(selected.category)}
                </div>
                <div className="flex-1 min-w-0">
                  <h2 className="text-white font-semibold">{selected.name}</h2>
                  <p className="text-white/40 text-sm truncate">{selected.short_description}</p>
                  {/* I/O type badges */}
                  {((selected.input_types?.length ?? 0) > 0 || (selected.output_types?.length ?? 0) > 0) && (
                    <div className="flex flex-wrap items-center gap-2 mt-2">
                      {selected.input_types?.map((t) => (
                        <span key={`in-${t}`} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs">
                          <FileText className="w-2.5 h-2.5 opacity-70" />
                          {t}
                        </span>
                      ))}
                      {selected.output_types?.map((t) => (
                        <span key={`out-${t}`} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-300 text-xs">
                          ↳ {t}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
                <div className="text-right text-xs text-white/30">
                  <p>v{selected.version}</p>
                  <p className="text-brand-400">{selected.free_trial_limit} trials</p>
                </div>
              </motion.div>
            )}

            {/* Model Parameters */}
            {selected && (selected.model_params?.length ?? 0) > 0 && (
              <div className="glass-card p-5">
                <h3 className="text-white font-medium flex items-center gap-2 mb-4">
                  <Hash className="w-4 h-4 text-purple-400" />
                  Model Settings
                </h3>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {selected.model_params.map((param) => (
                    <div key={param.name}>
                      <label className="text-white/60 text-xs uppercase tracking-wider font-medium mb-1.5 block">
                        {param.label}
                      </label>
                      {param.description && (
                        <p className="text-white/30 text-xs mb-2">{param.description}</p>
                      )}
                      {param.type === "select" && (
                        <select
                          value={params[param.name] ?? param.default ?? ""}
                          onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                          className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl px-3 py-2.5 text-white text-sm focus:outline-none focus:border-brand-500/40 appearance-none cursor-pointer"
                        >
                          {(param.options || []).map((opt) => (
                            <option key={opt.value} value={opt.value} className="bg-[#0e0e1a] text-white">
                              {opt.label}
                            </option>
                          ))}
                        </select>
                      )}
                      {param.type === "number" && (
                        <input
                          type="number"
                          value={params[param.name] ?? param.default ?? 0}
                          min={param.min}
                          max={param.max}
                          step={param.step ?? 1}
                          onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: parseFloat(e.target.value) }))}
                          className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl px-3 py-2.5 text-white text-sm focus:outline-none focus:border-brand-500/40"
                        />
                      )}
                      {param.type === "text" && (
                        <input
                          type="text"
                          value={params[param.name] ?? param.default ?? ""}
                          onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                          className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl px-3 py-2.5 text-white text-sm focus:outline-none focus:border-brand-500/40"
                        />
                      )}
                      {param.type === "boolean" && (
                        <label className="flex items-center gap-2 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={!!params[param.name]}
                            onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.checked }))}
                            className="w-4 h-4 rounded border-white/20 bg-white/5 text-brand-500 focus:ring-brand-500/30"
                          />
                          <span className="text-white/60 text-sm">{params[param.name] ? "Enabled" : "Disabled"}</span>
                        </label>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Input */}
            <div className="glass-card p-6">
              <div className="flex items-center justify-between mb-3">
                <h3 className="text-white font-medium flex items-center gap-2">
                  <Terminal className="w-4 h-4 text-brand-400" />
                  Input
                </h3>
                <div className="relative group">
                  <button className="text-xs text-brand-400 hover:text-brand-300 flex items-center gap-1">
                    Samples <ChevronDown className="w-3 h-3" />
                  </button>
                  <div className="absolute right-0 top-6 w-72 glass-card p-2 hidden group-hover:block z-10">
                    {SAMPLE_PROMPTS.map((p) => (
                      <button
                        key={p}
                        onClick={() => setPrompt(p)}
                        className="w-full text-left px-3 py-2 rounded-lg text-xs text-white/60 hover:text-white hover:bg-white/5 transition-all"
                      >
                        {p}
                      </button>
                    ))}
                  </div>
                </div>
              </div>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Enter your input here... (this is sent to the model's Docker container)"
                rows={6}
                className="input font-mono text-sm resize-none"
              />
              <div className="flex items-center justify-between mt-4">
                <span className="text-xs text-white/30">
                  {prompt.length} chars · {prompt.trim().split(/\s+/).filter(Boolean).length} words
                </span>
                <button
                  onClick={runModel}
                  disabled={running || !prompt.trim() || !selected}
                  className="btn-primary"
                >
                  {running ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" />
                      Running Container...
                    </>
                  ) : (
                    <>
                      <Play className="w-4 h-4" />
                      Run Model
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Output */}
            <AnimatePresence>
              {(result || running) && (
                <motion.div
                  initial={{ opacity: 0, y: 15 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: 15 }}
                  className="glass-card p-6"
                >
                  <div className="flex items-center justify-between mb-4">
                    <h3 className="text-white font-medium flex items-center gap-2">
                      {result ? (
                        <>
                          <span className={result.output_type === "error" ? "text-red-400" : "text-brand-400"}>
                            {OUTPUT_ICONS[result.output_type] || OUTPUT_ICONS.text}
                          </span>
                          {OUTPUT_LABELS[result.output_type] || "Output"}
                        </>
                      ) : (
                        <>
                          <Bot className="w-4 h-4 text-brand-400" />
                          Output
                        </>
                      )}
                    </h3>
                    <div className="flex items-center gap-4 text-xs text-white/40">
                      {result?.latency_ms ? (
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />
                          {result.latency_ms}ms
                        </span>
                      ) : null}
                      {result?.remaining_free_trials !== null && result?.remaining_free_trials !== undefined && (
                        <span className="text-brand-400">
                          {result.remaining_free_trials} trials left
                        </span>
                      )}
                      {result && result.output_type !== "text" && result.output_type !== "error" && (
                        <button
                          onClick={downloadFile}
                          className="flex items-center gap-1 text-brand-400 hover:text-brand-300 transition-colors"
                        >
                          <Download className="w-3 h-3" />
                          Download
                        </button>
                      )}
                    </div>
                  </div>

                  {running ? (
                    <div className="flex items-center gap-3 text-white/40 py-8 justify-center">
                      <div className="flex gap-1">
                        {[0, 1, 2].map((i) => (
                          <div
                            key={i}
                            className="w-2 h-2 rounded-full bg-brand-400 animate-bounce"
                            style={{ animationDelay: `${i * 0.15}s` }}
                          />
                        ))}
                      </div>
                      <span>Running Docker container...</span>
                    </div>
                  ) : result ? (
                    <OutputRenderer result={result} />
                  ) : null}
                </motion.div>
              )}
            </AnimatePresence>

            {/* Not logged in warning */}
            {!user && (
              <div className="glass-card p-5 border border-amber-500/20 bg-amber-500/5 flex items-center gap-4">
                <Zap className="w-5 h-5 text-amber-400 flex-shrink-0" />
                <div>
                  <p className="text-white font-medium text-sm">Sign in required</p>
                  <p className="text-white/40 text-sm">
                    Create a free account to start testing models.{" "}
                    <a href="/auth/register" className="text-brand-400 hover:underline">Sign up →</a>
                  </p>
                </div>
              </div>
            )}

            {/* How it works */}
            <div className="glass-card p-6 border border-white/5">
              <h3 className="text-white font-medium mb-4 flex items-center gap-2">
                <Bot className="w-4 h-4 text-brand-400" />
                How the Live Sandbox Works
              </h3>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-sm">
                {[
                  { step: "1", title: "Enter Input", desc: "Type your prompt or data in the input field above." },
                  { step: "2", title: "Docker Runs", desc: "Your input is sent to a real Docker container running the model." },
                  { step: "3", title: "Get Output", desc: "Results return as text, images, audio, video, Excel, or PDF." },
                ].map((s) => (
                  <div key={s.step} className="p-4 rounded-xl bg-white/2">
                    <div className="w-7 h-7 rounded-full bg-brand-500/20 text-brand-400 text-xs font-bold flex items-center justify-center mb-2">
                      {s.step}
                    </div>
                    <p className="text-white font-medium mb-0.5">{s.title}</p>
                    <p className="text-white/40 text-xs">{s.desc}</p>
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


/* ─── Output Renderer ─────────────────────────────────────────── */

function OutputRenderer({ result }: { result: SandboxResult }) {
  const { output_type, content, mime_type, filename } = result;

  if (output_type === "error") {
    return (
      <div className="p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-300 text-sm font-mono whitespace-pre-wrap">
        <div className="flex items-center gap-2 mb-2 text-red-400 font-medium">
          <AlertCircle className="w-4 h-4" />
          Execution Error
        </div>
        {content}
      </div>
    );
  }

  if (output_type === "text") {
    return (
      <div className="p-4 rounded-xl bg-brand-500/10 border border-brand-500/20 font-mono text-sm text-brand-100 whitespace-pre-wrap min-h-[80px] max-h-[500px] overflow-auto">
        {content || "(Empty output)"}
      </div>
    );
  }

  if (output_type === "image") {
    const src = `data:${mime_type};base64,${content}`;
    return (
      <div className="rounded-xl overflow-hidden bg-black/30 border border-white/5 p-2">
        <img
          src={src}
          alt={filename || "Model output"}
          className="max-w-full max-h-[500px] mx-auto rounded-lg object-contain"
        />
        {filename && <p className="mt-2 text-center text-xs text-white/30">{filename}</p>}
      </div>
    );
  }

  if (output_type === "video") {
    const src = `data:${mime_type};base64,${content}`;
    return (
      <div className="rounded-xl overflow-hidden bg-black/30 border border-white/5 p-2">
        <video
          controls
          className="max-w-full max-h-[500px] mx-auto rounded-lg"
          src={src}
        >
          Your browser does not support the video tag.
        </video>
        {filename && <p className="mt-2 text-center text-xs text-white/30">{filename}</p>}
      </div>
    );
  }

  if (output_type === "audio") {
    const src = `data:${mime_type};base64,${content}`;
    return (
      <div className="p-6 rounded-xl bg-black/30 border border-white/5">
        <div className="flex items-center gap-4 mb-4">
          <div className="w-14 h-14 rounded-2xl bg-brand-500/10 flex items-center justify-center flex-shrink-0">
            <Headphones className="w-7 h-7 text-brand-400" />
          </div>
          <div>
            <p className="text-white font-medium">{filename || "Generated Audio"}</p>
            <p className="text-white/40 text-sm">{mime_type}</p>
          </div>
        </div>
        <audio controls className="w-full" src={src}>
          Your browser does not support the audio element.
        </audio>
        <div className="mt-3 flex justify-end">
          <DownloadButton result={result} />
        </div>
      </div>
    );
  }

  if (output_type === "excel" || output_type === "pdf") {
    return (
      <div className="p-6 rounded-xl bg-white/3 border border-white/5 text-center">
        <div className="w-16 h-16 rounded-2xl bg-brand-500/10 flex items-center justify-center mx-auto mb-4">
          {output_type === "excel" ? (
            <Sheet className="w-8 h-8 text-emerald-400" />
          ) : (
            <FileDown className="w-8 h-8 text-red-400" />
          )}
        </div>
        <p className="text-white font-medium mb-1">{filename || `output.${output_type === "excel" ? "xlsx" : "pdf"}`}</p>
        <p className="text-white/40 text-sm mb-4">
          {output_type === "excel" ? "Excel spreadsheet" : "PDF document"} ready for download
        </p>
        <DownloadButton result={result} />
      </div>
    );
  }

  // Fallback
  return (
    <div className="p-4 rounded-xl bg-white/5 border border-white/10 text-white/60 text-sm font-mono whitespace-pre-wrap">
      {content || "(No output)"}
    </div>
  );
}

function DownloadButton({ result }: { result: SandboxResult }) {
  const download = () => {
    const byteString = atob(result.content);
    const ab = new ArrayBuffer(byteString.length);
    const ia = new Uint8Array(ab);
    for (let i = 0; i < byteString.length; i++) ia[i] = byteString.charCodeAt(i);
    const blob = new Blob([ab], { type: result.mime_type });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = result.filename || "output";
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <button onClick={download} className="btn-primary py-2 px-5 text-sm">
      <Download className="w-4 h-4" />
      Download File
    </button>
  );
}
