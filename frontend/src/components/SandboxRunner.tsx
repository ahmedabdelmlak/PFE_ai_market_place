"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Play, Bot, Zap, Clock, Download,
  FileText, Image as ImageIcon, Sheet, FileDown,
  AlertCircle, Loader2, Terminal, Headphones, ShoppingCart, Upload, Hash, X,
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelParam } from "@/types";
import { cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { toast } from "@/components/ui/Toaster";

type OutputType = "text" | "image" | "audio" | "csv" | "excel" | "pdf" | "file" | "error" | "info";

interface SandboxResult {
  model: string;
  input: string;
  output_type: OutputType;
  content: string;
  filename: string | null;
  mime_type: string;
  latency_ms: number;
  remaining_free_trials: number | null;
  queue_id?: string;
}

const OUTPUT_ICONS: Record<OutputType, JSX.Element> = {
  text: <FileText className="w-4 h-4" />,
  image: <ImageIcon className="w-4 h-4" />,
  audio: <Headphones className="w-4 h-4" />,
  csv: <FileText className="w-4 h-4" />,
  excel: <Sheet className="w-4 h-4" />,
  pdf: <FileDown className="w-4 h-4" />,
  file: <FileDown className="w-4 h-4" />,
  error: <AlertCircle className="w-4 h-4" />,
  info: <AlertCircle className="w-4 h-4" />,
};

const OUTPUT_LABELS: Record<OutputType, string> = {
  text: "Text Output",
  image: "Image Output",
  audio: "Audio Output",
  csv: "CSV File",
  excel: "Excel File",
  pdf: "PDF Document",
  file: "File",
  error: "Error",
  info: "Information",
};

export default function SandboxRunner({ model, onClose }: { model: AIModel; onClose?: () => void }) {
  const router = useRouter();
  const { user } = useAuthStore();
  const [prompt, setPrompt] = useState("");
  const [params, setParams] = useState<Record<string, any>>({});
  const [result, setResult] = useState<SandboxResult | null>(null);
  const [running, setRunning] = useState(false);
  const [sandboxFile, setSandboxFile] = useState<File | null>(null);
  const [queueId, setQueueId] = useState<string | null>(null);

  useEffect(() => {
    const defaults: Record<string, any> = {};
    (model.model_params || []).forEach((p: ModelParam) => {
      defaults[p.name] = p.default ?? (p.type === "boolean" ? false : p.type === "number" ? (p.min ?? 0) : "");
    });
    setParams(defaults);
  }, [model]);

  const runModel = async () => {
    if (!user) { router.push("/auth/login"); return; }
    if (!model || (!prompt.trim() && !sandboxFile)) return;
    setRunning(true);
    setResult(null);
    try {
      let data: any;
      if (sandboxFile) {
        const fd = new FormData();
        fd.append("prompt", prompt);
        fd.append("params", JSON.stringify(params));
        fd.append("file", sandboxFile);
        const res = await api.post(`/models/${model.id}/sandbox-upload`, fd, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        data = res.data;
      } else {
        const res = await api.post(`/models/${model.id}/sandbox`, { prompt, params });
        data = res.data;
      }

      if (data.status === "queued") {
        setQueueId(data.queue_id);
        toast(data.message, "info");
        setResult({
          model: model.name,
          input: prompt,
          output_type: "info",
          content: data.message,
          filename: null,
          mime_type: "text/plain",
          latency_ms: 0,
          remaining_free_trials: null,
          queue_id: data.queue_id,
        });
        setRunning(false);
        return;
      }

      setResult(data);
    } catch (e: any) {
      const detail = e.response?.data?.detail || "Error running model";
      toast(detail, "error");
      setResult({
        model: model.name,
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

  useEffect(() => {
    if (!queueId) return;
    const interval = setInterval(async () => {
      try {
        const { data } = await api.get(`/models/queue/${queueId}`);
        if (data.status === "running") toast(data.message, "info");
        if (data.status === "completed" || data.status === "timeout" || data.status === "rejected") {
          setQueueId(null);
          if (data.status === "timeout") toast("System is busy. Please try again later.", "error");
          clearInterval(interval);
        }
      } catch {}
    }, 5000);
    return () => clearInterval(interval);
  }, [queueId]);

  const downloadFile = () => {
    if (!result || !result.content || result.output_type === "text" || result.output_type === "error") return;
    try {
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
    } catch {
      toast("Failed to download file", "error");
    }
  };

  return (
    <div className="space-y-5">
      {/* Model Info */}
      <motion.div
        key={model.id}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        className="glass-card p-5 flex items-center gap-4"
      >
        <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-brand-600/30 to-purple-600/30 flex items-center justify-center text-2xl flex-shrink-0">
          <Bot className="w-6 h-6 text-brand-400" />
        </div>
        <div className="flex-1 min-w-0">
          <h2 className="text-white font-semibold">{model.name}</h2>
          <p className="text-white/40 text-sm truncate">{model.short_description}</p>
          {((model.input_types?.length ?? 0) > 0 || (model.output_types?.length ?? 0) > 0) && (
            <div className="flex flex-wrap items-center gap-2 mt-2">
              {model.input_types?.map((t) => (
                <span key={`in-${t}`} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs">
                  <FileText className="w-2.5 h-2.5 opacity-70" />{t}
                </span>
              ))}
              {model.output_types?.map((t) => (
                <span key={`out-${t}`} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-300 text-xs">
                  ↳ {t}
                </span>
              ))}
            </div>
          )}
        </div>
        <div className="text-right text-xs text-white/30">
          <p>v{model.version}</p>
          <p className="text-emerald-400">Unlimited</p>
        </div>
        {onClose && (
          <button onClick={onClose} className="p-2 rounded-lg hover:bg-white/5 text-white/40 hover:text-white transition-all">
            <X className="w-5 h-5" />
          </button>
        )}
      </motion.div>

      {/* Model Parameters */}
      {(model.model_params?.length ?? 0) > 0 && (
        <div className="glass-card p-5">
          <h3 className="text-white font-medium flex items-center gap-2 mb-4">
            <Hash className="w-4 h-4 text-purple-400" />
            Model Settings
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {model.model_params.map((param) => (
              <div key={param.name}>
                <label className="text-white/60 text-xs uppercase tracking-wider font-medium mb-1.5 block">
                  {param.label || param.name}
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
                    {(param.options || []).map((opt: any) => (
                      <option key={opt.value || opt} value={opt.value || opt} className="bg-[#0e0e1a] text-white">
                        {opt.label || opt}
                      </option>
                    ))}
                  </select>
                )}
                {param.type === "number" && (
                  <input
                    type="number"
                    min={param.min}
                    max={param.max}
                    step={param.step ?? 1}
                    value={params[param.name] ?? param.default ?? 0}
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
        </div>
        {(!model.input_types?.length || model.input_types?.includes("text")) && (
          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder={sandboxFile ? `What should the model do with ${sandboxFile.name}?` : "Enter your input here... (this is sent to the model's Docker container)"}
            rows={sandboxFile ? 3 : 6}
            className="input font-mono text-sm resize-none"
          />
        )}
        {(model.input_types?.length ?? 0) > 0 && model.input_types.some((t: string) => ["csv", "excel", "image", "audio", "pdf"].includes(t)) && (
          <div className="flex items-center gap-3 mt-3">
            {model.csv_template_path && model.input_types.includes("csv") && (
              <a href={`${process.env.NEXT_PUBLIC_API_URL || ""}/models/${model.id}/csv-template`}
                className="flex items-center gap-1.5 px-3 py-2 rounded-lg border border-amber-500/20 bg-amber-500/5 text-amber-300 text-xs font-medium hover:bg-amber-500/10 transition-all">
                <Download className="w-3.5 h-3.5" />
                CSV Template
              </a>
            )}
            <label className={cn("flex items-center gap-2 px-4 py-2 rounded-lg border cursor-pointer transition-all text-sm", sandboxFile ? "border-brand-500/30 bg-brand-500/10 text-brand-300" : "border-white/10 bg-white/5 text-white/50 hover:text-white hover:bg-white/10")}>
              <Upload className="w-4 h-4" />
              {sandboxFile ? sandboxFile.name : "Upload file (CSV, image, audio...)"}
              <input type="file" className="hidden" onChange={(e) => setSandboxFile(e.target.files?.[0] || null)} />
            </label>
            {sandboxFile && (
              <button onClick={() => setSandboxFile(null)} className="text-xs text-white/30 hover:text-red-400 transition-colors">
                Remove
              </button>
            )}
          </div>
        )}
        <div className="flex items-center justify-between mt-4">
          <span className="text-xs text-white/30">
            {prompt.length} chars · {prompt.trim().split(/\s+/).filter(Boolean).length} words
          </span>
          <button
            onClick={runModel}
            disabled={running || (!prompt.trim() && !sandboxFile)}
            className="btn-primary"
          >
            {running ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Running...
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
                    <Clock className="w-3 h-3" />{result.latency_ms}ms
                  </span>
                ) : null}
                {result?.remaining_free_trials !== null && result?.remaining_free_trials !== undefined && (
                  <span className="text-brand-400">{result.remaining_free_trials} trials left</span>
                )}
                {result && result.output_type !== "text" && result.output_type !== "error" && (
                  <button onClick={downloadFile} className="flex items-center gap-1 text-brand-400 hover:text-brand-300 transition-colors">
                    <Download className="w-3 h-3" />Download
                  </button>
                )}
              </div>
            </div>

            {running ? (
              <div className="flex items-center gap-3 text-white/40 py-8 justify-center">
                <div className="flex gap-1">
                  {[0, 1, 2].map((i) => (
                    <div key={i} className="w-2 h-2 rounded-full bg-brand-400 animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />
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
          <AlertCircle className="w-4 h-4" />Execution Error
        </div>
        {content || "Unknown error"}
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
      <div className="space-y-3">
        <div className="rounded-xl overflow-hidden bg-black/30 border border-white/5 p-2">
          <img src={src} alt="Model output" className="max-w-full max-h-[500px] mx-auto rounded-lg object-contain" />
        </div>
        <InlineDownload result={result} />
      </div>
    );
  }

  if (output_type === "audio") {
    const src = `data:${mime_type};base64,${content}`;
    return (
      <div className="space-y-3">
        <div className="p-6 rounded-xl bg-black/30 border border-white/5">
          <div className="flex items-center gap-4 mb-4">
            <div className="w-14 h-14 rounded-2xl bg-brand-500/10 flex items-center justify-center flex-shrink-0">
              <Headphones className="w-7 h-7 text-brand-400" />
            </div>
            <div>
              <p className="text-white font-medium">Generated Audio</p>
              <p className="text-white/40 text-sm">{filename ? `${filename} · ${mime_type}` : mime_type}</p>
            </div>
          </div>
          <audio controls className="w-full" src={src} />
        </div>
        <InlineDownload result={result} />
      </div>
    );
  }

  const fileIcon = output_type === "excel" ? <Sheet className="w-8 h-8 text-emerald-400" />
    : output_type === "pdf" ? <FileDown className="w-8 h-8 text-red-400" />
    : <FileText className="w-8 h-8 text-sky-400" />;
  const fileLabel = output_type === "excel" ? "Excel file"
    : output_type === "pdf" ? "PDF document"
    : output_type === "csv" ? "CSV file" : "File";

  return (
    <div className="p-6 rounded-xl bg-white/3 border border-white/5 text-center">
      <div className="w-16 h-16 rounded-2xl bg-brand-500/10 flex items-center justify-center mx-auto mb-4">{fileIcon}</div>
      <p className="text-white font-medium mb-1 break-all">{filename || "Output file"}</p>
      <p className="text-white/40 text-sm mb-6">{fileLabel} ready for download</p>
      <InlineDownload result={result} />
    </div>
  );
}

function InlineDownload({ result }: { result: SandboxResult }) {
  const handle = () => {
    try {
      let blob: Blob;
      if (result.output_type === "text") {
        blob = new Blob([result.content], { type: result.mime_type || "text/plain" });
      } else {
        const byteString = atob(result.content);
        const ab = new ArrayBuffer(byteString.length);
        const ia = new Uint8Array(ab);
        for (let i = 0; i < byteString.length; i++) ia[i] = byteString.charCodeAt(i);
        blob = new Blob([ab], { type: result.mime_type });
      }
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = result.filename || "output";
      a.click();
      URL.revokeObjectURL(url);
    } catch { toast("Failed to download file", "error"); }
  };

  return (
    <button onClick={handle} className="btn-primary py-2 px-5 text-sm">
      <Download className="w-4 h-4" />Download File
    </button>
  );
}
