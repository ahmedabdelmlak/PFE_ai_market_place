"use client";

import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Bot, CheckCircle2, XCircle, Star, Trash2,
  AlertTriangle, Search, RefreshCw, Play, Loader2,
  Clock, Download, FileText, Headphones, Image as ImageIcon,
  Sheet, FileDown, AlertCircle, X, Terminal, ChevronDown,
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelParam } from "@/types";
import { formatPrice, formatNumber, formatDate, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";

type OutputType = "text" | "image" | "audio" | "csv" | "excel" | "pdf" | "file" | "error";

interface TestResult {
  model: string;
  input: string;
  output_type: OutputType;
  content: string;
  filename: string | null;
  mime_type: string;
  latency_ms: number;
  params_used?: Record<string, any>;
  stdout?: string;
}

const OUTPUT_ICONS: Record<OutputType, React.ReactNode> = {
  text: <FileText className="w-4 h-4" />,
  image: <ImageIcon className="w-4 h-4" />,
  audio: <Headphones className="w-4 h-4" />,
  csv: <FileText className="w-4 h-4" />,
  excel: <Sheet className="w-4 h-4" />,
  pdf: <FileDown className="w-4 h-4" />,
  file: <FileDown className="w-4 h-4" />,
  error: <AlertCircle className="w-4 h-4" />,
};

const OUTPUT_LABELS: Record<OutputType, string> = {
  text: "Text Output", image: "Image Output",
  audio: "Audio Output", csv: "CSV File", excel: "Excel File", pdf: "PDF Document", file: "File", error: "Error",
};

function TestOutputRenderer({ result }: { result: TestResult }) {

  const downloadFile = () => {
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
      a.download = result.filename || `output.${result.output_type}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      toast("Failed to download file", "error");
    }
  };

  const getFileIcon = () => {
    switch (result.output_type) {
      case "excel":
        return <Sheet className="w-8 h-8 text-emerald-400" />;
      case "pdf":
        return <FileDown className="w-8 h-8 text-red-400" />;
      case "image":
        return <ImageIcon className="w-8 h-8 text-purple-400" />;
      case "audio":
        return <Headphones className="w-8 h-8 text-blue-400" />;
      default:
        return <FileText className="w-8 h-8 text-sky-400" />;
    }
  };

  const getFileTypeLabel = () => {
    switch (result.output_type) {
      case "excel":
        return "Excel file";
      case "pdf":
        return "PDF document";
      case "image":
        return "Image file";
      case "audio":
        return "Audio file";
      case "csv":
        return "CSV file";
      default:
        return "File";
    }
  };

  if (result.output_type === "error")
    return <pre className="text-red-400 text-sm font-mono whitespace-pre-wrap">{result.content}</pre>;

  // No file - just text output
  if (result.output_type === "text")
    return <pre className="text-white/80 text-sm font-mono whitespace-pre-wrap">{result.content || "(No output)"}</pre>;

  if (result.output_type === "image")
    return (
      <div className="space-y-3">
        <img
          key={result.content.slice(-16)}
          src={`data:${result.mime_type};base64,${result.content}`}
          alt="model output"
          className="max-w-full rounded-lg"
        />
        <button
          onClick={downloadFile}
          className="flex items-center gap-2 px-3 py-2 rounded-lg bg-white/5 border border-white/[0.08] text-white/60 hover:text-white text-xs transition-all"
        >
          <Download className="w-3.5 h-3.5" /> Download image
        </button>
      </div>
    );

  if (result.output_type === "audio")
    return (
      <div className="space-y-3">
        <div className="p-4 rounded-xl bg-white/[0.03] border border-white/[0.06]">
          <audio
            key={result.content.slice(-16)}
            controls
            src={`data:${result.mime_type};base64,${result.content}`}
            className="w-full"
          />
        </div>
        <div className="flex items-center gap-3">
          <p className="text-white/50 text-xs">
            {result.filename} · {(result.content.length * 0.75 / 1024).toFixed(1)} KB
          </p>
          <button
            onClick={downloadFile}
            className="flex items-center gap-2 px-3 py-2 rounded-lg bg-brand-500/20 border border-brand-500/30 text-brand-400 hover:bg-brand-500/30 text-xs font-medium transition-all"
          >
            <Download className="w-3.5 h-3.5" /> Download audio
          </button>
        </div>
      </div>
    );

  // Generic file download (csv, excel, pdf, or other)
  return (
    <div className="p-5 rounded-xl bg-white/[0.03] border border-white/[0.06] text-center">
      <div className="w-14 h-14 rounded-2xl bg-amber-500/10 flex items-center justify-center mx-auto mb-3">
        {getFileIcon()}
      </div>
      <p className="text-white font-medium mb-1 break-all">{result.filename}</p>
      <p className="text-white/40 text-xs mb-3">{getFileTypeLabel()} ready for download</p>
      <button
        onClick={downloadFile}
        className="flex items-center justify-center gap-2 px-4 py-2 rounded-lg bg-amber-500/20 border border-amber-500/30 text-amber-300 text-sm hover:bg-amber-500/30 transition-all w-full"
      >
        <Download className="w-4 h-4" /> Download file
      </button>
    </div>
  );
}

function TestModelModal({ model, onClose }: { model: AIModel; onClose: () => void }) {
  const [prompt, setPrompt] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [params, setParams] = useState<Record<string, any>>(() => {
    const defaults: Record<string, any> = {};
    (model.model_params || []).forEach((p: ModelParam) => {
      defaults[p.name] = p.default ?? (p.type === "boolean" ? false : p.type === "number" ? (p.min ?? 0) : "");
    });
    return defaults;
  });
  const [result, setResult] = useState<TestResult | null>(null);
  const [running, setRunning] = useState(false);
  const [showLogs, setShowLogs] = useState(false);

  const hasFileInput = model.input_types?.some(t => ["image", "audio", "csv", "excel", "pdf"].includes(t));
  const hasTextInput = !model.input_types || model.input_types.length === 0 || model.input_types.includes("text");
  const fileOnly = hasFileInput && !hasTextInput;

  const runTest = async () => {
    if (!prompt.trim() && !file) return;
    setRunning(true);
    setResult(null);
    try {
      const formData = new FormData();
      formData.append("prompt", prompt);
      formData.append("params", JSON.stringify(params));
      if (file) {
        formData.append("file", file);
      }

      const { data } = await api.post(`/admin/models/${model.id}/test`, formData, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 300000 
      });
      setResult(data);
    } catch (e: any) {
      const detail = e.response?.data?.detail || "Error running model";
      toast(detail, "error");
      setResult({ model: model.name, input: prompt, output_type: "error", content: detail, filename: null, mime_type: "text/plain", latency_ms: 0, params_used: params });
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={onClose} />
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.95 }}
        className="relative w-full max-w-2xl bg-[#0e0e1a] border border-white/[0.08] rounded-2xl shadow-2xl overflow-hidden"
      >
        {/* Header */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.06]">
          <div>
            <h2 className="text-white font-semibold flex items-center gap-2">
              <Play className="w-4 h-4 text-amber-400" /> Test Model
            </h2>
            <p className="text-white/40 text-xs mt-0.5">{model.name} · {model.category}</p>
          </div>
          <button onClick={onClose} className="p-1.5 rounded-lg hover:bg-white/5 text-white/40 hover:text-white transition-all">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-6 space-y-4 max-h-[75vh] overflow-y-auto">
          {!model.docker_image_tag && (
            <div className="flex items-center gap-2 p-3 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400 text-sm">
              <AlertTriangle className="w-4 h-4 flex-shrink-0" />
              This model has no Docker image uploaded — testing is unavailable.
            </div>
          )}

          {/* Model Parameters */}
          {(model.model_params?.length ?? 0) > 0 && (
            <div className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
              <h3 className="text-white/70 text-sm font-medium mb-3">Model Settings</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {model.model_params.map((param: ModelParam) => (
                  <div key={param.name}>
                    <label className="text-white/50 text-xs uppercase tracking-wider font-medium mb-1 block">
                      {param.label}
                    </label>
                    {param.description && <p className="text-white/30 text-xs mb-1">{param.description}</p>}
                    {param.type === "select" && (
                      <select
                        value={params[param.name] ?? param.default ?? ""}
                        onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                        className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-amber-500/30 appearance-none"
                      >
                        {(param.options || []).map((opt) => (
                          <option key={opt.value} value={opt.value} className="bg-[#0e0e1a] text-white">{opt.label}</option>
                        ))}
                      </select>
                    )}
                    {param.type === "number" && (
                      <input type="number" value={params[param.name] ?? param.default ?? 0} min={param.min} max={param.max} step={param.step ?? 1}
                        onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: parseFloat(e.target.value) }))}
                        className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-amber-500/30" />
                    )}
                    {param.type === "text" && (
                      <input type="text" value={params[param.name] ?? param.default ?? ""}
                        onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.value }))}
                        className="w-full bg-white/[0.04] border border-white/[0.08] rounded-lg px-3 py-2 text-white text-sm focus:outline-none focus:border-amber-500/30" />
                    )}
                    {param.type === "boolean" && (
                      <label className="flex items-center gap-2 cursor-pointer">
                        <input type="checkbox" checked={!!params[param.name]}
                          onChange={(e) => setParams((prev) => ({ ...prev, [param.name]: e.target.checked }))}
                          className="w-4 h-4 rounded border-white/20 bg-white/5 text-amber-500" />
                        <span className="text-white/60 text-sm">{params[param.name] ? "Enabled" : "Disabled"}</span>
                      </label>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Input */}
          {hasTextInput && (
            <div>
              <label className="text-white/50 text-xs uppercase tracking-wider font-medium mb-2 flex items-center gap-1.5">
                <Terminal className="w-3.5 h-3.5" /> Text Input
              </label>
              <textarea
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                placeholder="Enter test input to send to the model..."
                rows={4}
                disabled={!model.docker_image_tag}
                className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl px-4 py-3 text-white text-sm font-mono resize-none placeholder-white/20 focus:outline-none focus:border-white/20 disabled:opacity-40"
              />
            </div>
          )}
          {hasFileInput && (
            <div className={`bg-white/[0.03] border border-white/[0.06] rounded-xl p-4 ${fileOnly ? "border-amber-500/20 bg-amber-500/[0.03]" : ""}`}>
              <label className="text-white/50 text-xs uppercase tracking-wider font-medium mb-2 flex items-center gap-1.5">
                <FileDown className="w-3.5 h-3.5" /> File Input ({model.input_types?.filter(t => t !== "text").join(", ")})
              </label>
              {fileOnly && (
                <p className="text-amber-400/70 text-xs mb-3">
                  This model expects a file input. Upload your {model.input_types?.filter(t => t !== "text").map(t => t.toUpperCase()).join(" or ")} file below to run the test.
                </p>
              )}
              {model.csv_template_path && model.input_types.includes("csv") && (
                <div className="mb-3">
                  <a href={`${process.env.NEXT_PUBLIC_API_URL || ""}/models/${model.id}/csv-template`}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-amber-500/20 bg-amber-500/5 text-amber-300 text-xs font-medium hover:bg-amber-500/10 transition-all">
                    <Download className="w-3.5 h-3.5" />
                    Download CSV Template
                  </a>
                </div>
              )}
              <div className="flex items-center gap-3">
                <input 
                  type="file" 
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  disabled={!model.docker_image_tag}
                  accept={model.input_types?.filter(t => t !== "text").map(t => `.${t}`).join(",") || undefined}
                  className="text-white text-sm file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-white/10 file:text-white hover:file:bg-white/20"
                />
                {file && (
                  <span className="text-emerald-400 text-xs flex items-center gap-1">
                    <CheckCircle2 className="w-3.5 h-3.5" /> {file.name} ({(file.size / 1024).toFixed(1)} KB)
                  </span>
                )}
              </div>
            </div>
          )}

          {/* Run button */}
          <div className="flex items-center justify-between">
            <span className="text-xs text-white/30">
              {hasTextInput && `${prompt.length} chars`}
              {hasTextInput && file ? " | " : ""}
              {file ? `${file.name}` : ""}
            </span>
            <button
              onClick={runTest}
              disabled={running || (!prompt.trim() && !file) || !model.docker_image_tag}
              className="flex items-center gap-2 px-4 py-2 rounded-xl bg-amber-500/20 border border-amber-500/30 text-amber-300 hover:bg-amber-500/30 text-sm font-medium transition-all disabled:opacity-40 disabled:cursor-not-allowed"
            >
              {running ? <><Loader2 className="w-4 h-4 animate-spin" /> Running...</> : <><Play className="w-4 h-4" /> Run Test</>}
            </button>
          </div>

          {/* Output */}
          <AnimatePresence>
            {(result || running) && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-white/70 text-sm font-medium flex items-center gap-1.5">
                    {result ? (
                      <span className={result.output_type === "error" ? "text-red-400" : "text-emerald-400"}>
                        {OUTPUT_ICONS[result.output_type]}
                      </span>
                    ) : <Bot className="w-4 h-4 text-amber-400" />}
                    {result ? OUTPUT_LABELS[result.output_type] : "Output"}
                  </h3>
                  <div className="flex items-center gap-2">
                    {result?.latency_ms ? (
                      <span className="text-xs text-white/30 flex items-center gap-1">
                        <Clock className="w-3 h-3" /> {result.latency_ms}ms
                      </span>
                    ) : null}
                    {result && (
                      <button
                        onClick={() => setShowLogs(!showLogs)}
                        className={cn(
                          "flex items-center gap-1 px-2 py-1 rounded-lg text-xs font-medium transition-all",
                          showLogs
                            ? "bg-amber-500/15 border border-amber-500/30 text-amber-300"
                            : "bg-white/5 border border-white/[0.08] text-white/40 hover:text-white/70"
                        )}
                      >
                        <Terminal className="w-3 h-3" />
                        Log
                        <ChevronDown className={cn("w-3 h-3 transition-transform", showLogs && "rotate-180")} />
                      </button>
                    )}
                  </div>
                </div>
                {result?.params_used && Object.keys(result.params_used).length > 0 && (
                  <div className="mb-3 flex flex-wrap gap-2">
                    {Object.entries(result.params_used).map(([k, v]) => (
                      <span key={k} className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-300 text-xs font-mono">
                        {k}: <span className="font-bold">{String(v)}</span>
                      </span>
                    ))}
                  </div>
                )}
                {running ? (
                  <div className="flex items-center gap-3 text-white/40 py-6 justify-center">
                    <div className="flex gap-1">
                      {[0, 1, 2].map((i) => (
                        <div key={i} className="w-2 h-2 rounded-full bg-amber-400 animate-bounce" style={{ animationDelay: `${i * 0.15}s` }} />
                      ))}
                    </div>
                    <span className="text-sm">Running Docker container...</span>
                  </div>
                ) : result ? (
                  <TestOutputRenderer result={result} />
                ) : null}

                {/* ─── Execution Logs ─── */}
                <AnimatePresence>
                  {showLogs && result && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: "auto" }}
                      exit={{ opacity: 0, height: 0 }}
                      className="overflow-hidden"
                    >
                      <div className="mt-4 pt-4 border-t border-white/[0.06] space-y-3">
                        <h4 className="text-white/50 text-xs uppercase tracking-wider font-medium">Execution Logs</h4>

                        {/* Docker commands */}
                        <div>
                          <p className="text-white/40 text-[10px] uppercase tracking-wider mb-2">Docker Commands</p>
                          <div className="space-y-0.5 font-mono text-xs">
                            {[
                              `docker create \\`,
                              `  --name aimarket-sandbox-xxx \\`,
                              `  --memory=4096m --cpus=1 --network=none \\`,
                              `  ${model.docker_image_tag}`,
                              ``,
                              `# Inject input files`,
                              `docker cp staging/ ${model.docker_image_tag?.split(":")[0] || "container"}:/`,
                              ``,
                              `# Run model`,
                              `docker start -a ${model.docker_image_tag?.split(":")[0] || "container"}`,
                              ``,
                              `# Extract output`,
                              `docker cp ${model.docker_image_tag?.split(":")[0] || "container"}:/sandbox/output/. ./output/`,
                              ``,
                              `# Cleanup`,
                              `docker rm -f aimarket-sandbox-xxx`,
                            ].map((line, i) => (
                              <div key={i} className="flex">
                                <span className="text-emerald-400/60 select-none mr-2 flex-shrink-0 w-4">{line.startsWith("#") ? "#" : line ? "$" : ""}</span>
                                <code className={cn(line.startsWith("#") ? "text-white/30 italic" : "text-emerald-300/80")}>{line}</code>
                              </div>
                            ))}
                          </div>
                        </div>

                        {/* Container stdout */}
                        {result.stdout && (
                          <div>
                            <p className="text-white/40 text-[10px] uppercase tracking-wider mb-2">Container Output (stdout)</p>
                            <pre className="rounded-lg bg-black/40 border border-white/[0.06] p-3 text-xs font-mono text-white/70 whitespace-pre-wrap max-h-40 overflow-auto">
                              {result.stdout}
                            </pre>
                          </div>
                        )}

                        {/* Error output */}
                        {result.output_type === "error" && (
                          <div>
                            <p className="text-red-400/60 text-[10px] uppercase tracking-wider mb-2">Error Details</p>
                            <pre className="rounded-lg bg-red-500/5 border border-red-500/10 p-3 text-xs font-mono text-red-300/80 whitespace-pre-wrap max-h-40 overflow-auto">
                              {result.content}
                            </pre>
                          </div>
                        )}
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.div>
    </div>
  );
}

export default function AdminModelsPage() {
  const router = useRouter();
  const { loadFromStorage } = useAuthStore();
  const [allModels, setAllModels] = useState<AIModel[]>([]);
  const [pendingModels, setPendingModels] = useState<AIModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState("all");
  const [search, setSearch] = useState("");
  const [testingModel, setTestingModel] = useState<AIModel | null>(null);
  const [rejectDialog, setRejectDialog] = useState<{ modelId: string; modelName: string } | null>(null);
  const [rejectReason, setRejectReason] = useState("");
  const [rejecting, setRejecting] = useState(false);

  useEffect(() => {
    loadFromStorage();
    const u = useAuthStore.getState().user;
    if (!u) { router.push("/auth/login"); return; }
    if (u.role !== "admin") { router.push("/"); return; }
    fetchModels();
  }, []);

  const fetchModels = useCallback(async () => {
    setLoading(true);
    try {
      const [modelsRes, pendingRes] = await Promise.all([
        api.get("/admin/models"),
        api.get("/admin/models/pending"),
      ]);
      setAllModels(modelsRes.data);
      setPendingModels(pendingRes.data);
    } catch (e: any) {
      console.error("Admin models fetch failed:", e?.response?.status || e);
    } finally { setLoading(false); }
  }, []);

  const approve = async (id: string) => {
    try {
      await api.patch(`/admin/models/${id}/approve`);
      toast("Model approved!", "success");
      setPendingModels((p) => p.filter((m) => m.id !== id));
      setAllModels((m) => m.map((x) => (x.id === id ? { ...x, status: "approved" as const } : x)));
    } catch { toast("Error approving model", "error"); }
  };

  const reject = async (id: string) => {
    const model = allModels.find(m => m.id === id) || pendingModels.find(m => m.id === id);
    setRejectDialog({ modelId: id, modelName: model?.name || "Unknown" });
    setRejectReason("");
  };

  const confirmReject = async () => {
    const modelId = rejectDialog?.modelId;
    if (!modelId) return;
    setRejecting(true);
    try {
      await api.patch(`/admin/models/${modelId}/reject`, { reason: rejectReason.trim() });
      toast("Model rejected and developer notified", "warning");
      setPendingModels((p) => p.filter((m) => m.id !== modelId));
      setAllModels((m) => m.map((x) => (x.id === modelId ? { ...x, status: "rejected" as const } : x)));
      setRejectDialog(null);
      setRejectReason("");
    } catch { toast("Error rejecting model", "error"); }
    finally { setRejecting(false); }
  };

  const toggleFeature = async (id: string) => {
    try {
      const { data } = await api.patch(`/admin/models/${id}/feature`);
      toast(data.is_featured ? "Model featured!" : "Model unfeatured", "success");
      setAllModels((m) => m.map((x) => (x.id === id ? { ...x, is_featured: data.is_featured } : x)));
    } catch { toast("Error toggling feature", "error"); }
  };

  const deleteModel = async (id: string) => {
    if (!confirm("Delete this model permanently?")) return;
    try {
      await api.delete(`/admin/models/${id}`);
      toast("Model deleted", "success");
      setAllModels((m) => m.filter((x) => x.id !== id));
      setPendingModels((p) => p.filter((x) => x.id !== id));
    } catch { toast("Error deleting model", "error"); }
  };

  const filtered = allModels.filter((m) => {
    const matchFilter = filter === "all" || m.status === filter;
    const matchSearch = !search ||
      m.name.toLowerCase().includes(search.toLowerCase()) ||
      m.developer?.username?.toLowerCase().includes(search.toLowerCase());
    return matchFilter && matchSearch;
  });

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        {[1, 2, 3, 4].map((i) => <div key={i} className="h-20 bg-white/5 rounded-xl animate-pulse" />)}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <AnimatePresence>
        {testingModel && (
          <TestModelModal model={testingModel} onClose={() => setTestingModel(null)} />
        )}
        {rejectDialog && (
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
            <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" onClick={() => !rejecting && setRejectDialog(null)} />
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="relative w-full max-w-lg bg-[#0e0e1a] border border-white/[0.08] rounded-2xl shadow-2xl overflow-hidden"
            >
              <div className="flex items-center justify-between px-6 py-4 border-b border-white/[0.06]">
                <div>
                  <h2 className="text-white font-semibold flex items-center gap-2">
                    <XCircle className="w-5 h-5 text-red-400" /> Reject Model
                  </h2>
                  <p className="text-white/40 text-xs mt-0.5">{rejectDialog.modelName}</p>
                </div>
                <button onClick={() => !rejecting && setRejectDialog(null)} className="p-1.5 rounded-lg hover:bg-white/5 text-white/40 hover:text-white transition-all">
                  <X className="w-5 h-5" />
                </button>
              </div>
              <div className="p-6 space-y-4">
                <div>
                  <label className="text-white/60 text-sm font-medium mb-2 block">
                    Rejection Reason <span className="text-red-400">*</span>
                  </label>
                  <textarea
                    value={rejectReason}
                    onChange={(e) => setRejectReason(e.target.value)}
                    placeholder="Explain why this model is being rejected. This message will be sent to the developer as a notification."
                    rows={4}
                    disabled={rejecting}
                    className="w-full bg-white/[0.04] border border-white/[0.08] rounded-xl px-4 py-3 text-white text-sm resize-none placeholder-white/20 focus:outline-none focus:border-red-500/30 disabled:opacity-40"
                  />
                  <p className="text-white/30 text-xs mt-1.5">
                    This reason will be included in the notification sent to the developer.
                  </p>
                </div>
                <div className="flex justify-end gap-3">
                  <button
                    onClick={() => setRejectDialog(null)}
                    disabled={rejecting}
                    className="px-4 py-2 rounded-lg bg-white/5 border border-white/[0.08] text-white/60 hover:text-white text-sm transition-all disabled:opacity-40"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={confirmReject}
                    disabled={rejecting || !rejectReason.trim()}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-red-500/20 border border-red-500/30 text-red-400 hover:bg-red-500/30 text-sm font-medium transition-all disabled:opacity-40 disabled:cursor-not-allowed"
                  >
                    {rejecting ? (
                      <><Loader2 className="w-4 h-4 animate-spin" /> Rejecting...</>
                    ) : (
                      <><XCircle className="w-4 h-4" /> Confirm Rejection</>
                    )}
                  </button>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Model Management</h1>
          <p className="text-white/40 text-sm mt-1">Review, approve, and manage all AI models</p>
        </div>
        <button onClick={fetchModels}
          className="flex items-center gap-2 px-4 py-2 rounded-xl bg-white/5 border border-white/[0.08] text-white/60 hover:text-white text-sm transition-all">
          <RefreshCw className="w-4 h-4" /> Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Total Models", value: allModels.length, color: "text-purple-400" },
          { label: "Approved", value: allModels.filter((m) => m.status === "approved").length, color: "text-emerald-400" },
          { label: "Pending", value: pendingModels.length, color: "text-amber-400" },
          { label: "Featured", value: allModels.filter((m) => m.is_featured).length, color: "text-yellow-400" },
        ].map((s) => (
          <div key={s.label} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
            <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
            <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      {/* Pending Approvals */}
      {pendingModels.length > 0 && (
        <div className="bg-amber-500/[0.03] border border-amber-500/20 rounded-2xl p-6">
          <h2 className="text-white font-semibold text-lg mb-4 flex items-center gap-2">
            <AlertTriangle className="w-5 h-5 text-amber-400" />
            Pending Approval ({pendingModels.length})
          </h2>
          <div className="space-y-3">
            {pendingModels.map((m) => (
              <div key={m.id} className="p-4 rounded-xl bg-amber-500/5 border border-amber-500/10">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1 min-w-0">
                    <h3 className="text-white font-medium">{m.name}</h3>
                    <p className="text-white/40 text-sm mt-0.5 line-clamp-1">{m.short_description}</p>
                    <div className="flex items-center gap-3 mt-2 text-xs text-white/30">
                      <span>by {m.developer?.username}</span>
                      <span>&middot;</span>
                      <span className="uppercase">{m.category}</span>
                      <span>&middot;</span>
                      <span>{formatPrice(m.price)}</span>
                      <span>&middot;</span>
                      <span>{formatDate(m.created_at)}</span>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <button onClick={() => setTestingModel(m)}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-amber-500/10 border border-amber-500/20 text-amber-400 hover:bg-amber-500/20 text-sm transition-all">
                      <Play className="w-4 h-4" /> Try
                    </button>
                    <button onClick={() => reject(m.id)}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-red-500/10 border border-red-500/20 text-red-400 hover:bg-red-500/20 text-sm transition-all">
                      <XCircle className="w-4 h-4" /> Reject
                    </button>
                    <button onClick={() => approve(m.id)}
                      className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 hover:bg-emerald-500/20 text-sm transition-all">
                      <CheckCircle2 className="w-4 h-4" /> Approve
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* All Models */}
      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-5 gap-4">
          <h2 className="text-white font-semibold text-lg flex items-center gap-2">
            <Bot className="w-5 h-5 text-purple-400" />
            All Models ({filtered.length})
          </h2>
          <div className="flex items-center gap-3">
            <div className="flex gap-1 p-0.5 rounded-lg bg-white/5 border border-white/[0.08]">
              {["all", "approved", "pending", "rejected"].map((f) => (
                <button key={f} onClick={() => setFilter(f)}
                  className={cn(
                    "px-3 py-1.5 rounded-md text-xs font-medium transition-all capitalize",
                    filter === f ? "bg-brand-600 text-white" : "text-white/40 hover:text-white"
                  )}>
                  {f}
                </button>
              ))}
            </div>
            <div className="relative w-56">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
              <input type="text" placeholder="Search models..." value={search} onChange={(e) => setSearch(e.target.value)}
                className="input pl-9 py-2 text-sm" />
            </div>
          </div>
        </div>

        {/* Table */}
        <div className="hidden lg:grid grid-cols-12 gap-4 px-4 py-2 text-xs text-white/30 font-medium border-b border-white/[0.06] mb-2">
          <div className="col-span-4">Model</div>
          <div className="col-span-2">Developer</div>
          <div className="col-span-1">Category</div>
          <div className="col-span-1">Price</div>
          <div className="col-span-1">Status</div>
          <div className="col-span-1">Downloads</div>
          <div className="col-span-2 text-right">Actions</div>
        </div>

        {filtered.length === 0 ? (
          <div className="text-center py-12">
            <Bot className="w-12 h-12 text-white/10 mx-auto mb-3" />
            <p className="text-white/30">No models found</p>
          </div>
        ) : (
          <div className="space-y-1">
            {filtered.map((m) => (
              <motion.div key={m.id} initial={{ opacity: 0 }} animate={{ opacity: 1 }}
                className="lg:grid lg:grid-cols-12 gap-4 items-center p-4 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all">
                <div className="lg:col-span-4 min-w-0">
                  <div className="flex items-center gap-2">
                    <p className="text-white text-sm font-medium truncate">{m.name}</p>
                    {m.is_featured && <Star className="w-3.5 h-3.5 text-amber-400 flex-shrink-0 fill-amber-400" />}
                  </div>
                  <p className="text-white/30 text-xs truncate mt-0.5">{m.short_description}</p>
                </div>
                <div className="lg:col-span-2 text-white/60 text-sm truncate mt-2 lg:mt-0">{m.developer?.username}</div>
                <div className="lg:col-span-1 mt-1 lg:mt-0"><span className="text-xs text-white/40 uppercase">{m.category}</span></div>
                <div className="lg:col-span-1 text-white/60 text-sm mt-1 lg:mt-0">{formatPrice(m.price)}</div>
                <div className="lg:col-span-1 mt-1 lg:mt-0">
                  <span className={cn(
                    "px-2 py-0.5 rounded-full text-[10px] font-bold",
                    m.status === "approved" ? "bg-emerald-500/20 text-emerald-400" :
                    m.status === "pending" ? "bg-amber-500/20 text-amber-400" :
                    "bg-red-500/20 text-red-400"
                  )}>{m.status}</span>
                </div>
                <div className="lg:col-span-1 text-white/40 text-sm mt-1 lg:mt-0">{formatNumber(m.total_downloads)}</div>
                <div className="lg:col-span-2 flex items-center lg:justify-end gap-1 mt-3 lg:mt-0">
                  {m.status === "pending" && (
                    <>
                      <button onClick={() => setTestingModel(m)} className="p-1.5 rounded-lg hover:bg-amber-500/10 text-amber-400/60 hover:text-amber-400 transition-all" title="Try Model">
                        <Play className="w-4 h-4" />
                      </button>
                      <button onClick={() => approve(m.id)} className="p-1.5 rounded-lg hover:bg-emerald-500/10 text-emerald-400/60 hover:text-emerald-400 transition-all" title="Approve">
                        <CheckCircle2 className="w-4 h-4" />
                      </button>
                      <button onClick={() => reject(m.id)} className="p-1.5 rounded-lg hover:bg-red-500/10 text-red-400/60 hover:text-red-400 transition-all" title="Reject">
                        <XCircle className="w-4 h-4" />
                      </button>
                    </>
                  )}
                  <button onClick={() => toggleFeature(m.id)} className={cn(
                    "p-1.5 rounded-lg transition-all",
                    m.is_featured ? "hover:bg-amber-500/10 text-amber-400" : "hover:bg-white/5 text-white/30 hover:text-white/60"
                  )} title={m.is_featured ? "Unfeature" : "Feature"}>
                    <Star className={cn("w-4 h-4", m.is_featured && "fill-amber-400")} />
                  </button>
                  <button onClick={() => deleteModel(m.id)} className="p-1.5 rounded-lg hover:bg-red-500/10 text-white/20 hover:text-red-400 transition-all" title="Delete">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
