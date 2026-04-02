"use client";

import { useEffect, useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Plus, Upload, TrendingUp, DollarSign, Star, Download,
  Clock, CheckCircle2, XCircle, Code2, Bot, ChevronRight,
  FileText, AlertTriangle, History, ChevronDown, Loader2,
  Image as ImageIcon, Video, Headphones, Sheet, Info, Copy, ClipboardCheck,
  Trash2, Settings2, ToggleLeft,
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelCategory, ModelParam, ModelParamOption, UploadHistoryRecord } from "@/types";
import { useAuthStore } from "@/store/authStore";
import { useRouter } from "next/navigation";
import { formatPrice, formatNumber, getCategoryColor, getCategoryIcon, formatDate, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

const STATUS_ICONS: Record<string, JSX.Element> = {
  approved: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  pending: <Clock className="w-4 h-4 text-amber-400" />,
  rejected: <XCircle className="w-4 h-4 text-red-400" />,
  draft: <Code2 className="w-4 h-4 text-white/30" />,
  testing: <Loader2 className="w-4 h-4 text-blue-400 animate-spin" />,
  test_passed: <CheckCircle2 className="w-4 h-4 text-emerald-400" />,
  test_failed: <XCircle className="w-4 h-4 text-red-400" />,
};

const UPLOAD_STATUS_LABELS: Record<string, { label: string; color: string }> = {
  testing: { label: "Testing...", color: "text-blue-400 bg-blue-500/10 border-blue-500/20" },
  test_passed: { label: "Test Passed – Awaiting Admin", color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" },
  test_failed: { label: "Test Failed", color: "text-red-400 bg-red-500/10 border-red-500/20" },
  approved: { label: "Approved", color: "text-emerald-400 bg-emerald-500/10 border-emerald-500/20" },
  rejected: { label: "Rejected by Admin", color: "text-red-400 bg-red-500/10 border-red-500/20" },
};

const CATEGORIES: ModelCategory[] = ["nlp", "vision", "audio", "multimodal", "code", "data", "other"];

const IO_TYPES = [
  { value: "text",  label: "Text",       icon: <FileText   className="w-3.5 h-3.5" /> },
  { value: "image", label: "Image",      icon: <ImageIcon  className="w-3.5 h-3.5" /> },
  { value: "video", label: "Video",      icon: <Video      className="w-3.5 h-3.5" /> },
  { value: "audio", label: "Audio",      icon: <Headphones className="w-3.5 h-3.5" /> },
  { value: "excel", label: "Excel / CSV",icon: <Sheet      className="w-3.5 h-3.5" /> },
];

type TabKey = "models" | "history";

const CATEGORY_TASK: Record<string, string> = {
  nlp:        "NLP / natural language processing (text input → text output)",
  vision:     "computer vision / image processing",
  audio:      "audio processing / speech recognition or synthesis",
  multimodal: "multimodal AI (mixed input/output types)",
  code:       "code generation, analysis, or debugging",
  data:       "tabular data analysis / structured data processing",
  other:      "general AI inference task",
};

const IO_OUTPUT_FORMATS: Record<string, string> = {
  text:  "plain text file (.txt)",
  image: "image file (.png or .jpg)",
  audio: "audio file (.wav or .mp3)",
  video: "video file (.mp4 or .webm)",
  excel: "spreadsheet (.xlsx or .csv)",
};

const IO_INPUT_NOTES: Record<string, string> = {
  text:  "Read the user's plain-text prompt from /sandbox/input.txt",
  image: "Read the image path or base64 data from /sandbox/input.txt — the actual file may be at /sandbox/input_image.*",
  audio: "Read the audio file path from /sandbox/input.txt — the actual audio file may be at /sandbox/input_audio.*",
  video: "Read the video file path from /sandbox/input.txt — the video file may be at /sandbox/input_video.*",
  excel: "Read the CSV/Excel file path from /sandbox/input.txt — the data file may be at /sandbox/input_data.*",
};

function buildDockerPrompt(form: {
  name: string; category: string; short_description: string;
  tech_stack: string; input_types: string[]; output_types: string[];
  example_input: string; example_output: string;
}, modelParams: ModelParam[]): string {
  const modelName    = form.name           || "[Your model name]";
  const task         = CATEGORY_TASK[form.category] ?? "general AI inference task";
  const desc         = form.short_description || "[no description provided]";
  const techStack    = form.tech_stack     || "[specify: e.g. PyTorch, HuggingFace Transformers, OpenCV, Whisper]";
  const inputs       = form.input_types.length  ? form.input_types.join(", ")  : "[specify input types]";
  const outputs      = form.output_types.length ? form.output_types.join(", ") : "[specify output types]";

  const outputFormats = form.output_types.length
    ? form.output_types.map((t) => IO_OUTPUT_FORMATS[t] ?? t).join("  |  ")
    : "[e.g. plain text / PNG image / WAV audio / CSV]";

  const inputNotes = form.input_types.length
    ? form.input_types.map((t) => `   - ${IO_INPUT_NOTES[t] ?? `Handle "${t}" input appropriately`}`).join("\n")
    : "   - Read the user's prompt from /sandbox/input.txt";

  const exampleIn  = form.example_input  || "(no example provided)";
  const exampleOut = form.example_output || "(no example provided)";

  const paramsSection = modelParams.length > 0
    ? `\n━━━ MODEL PARAMETERS (from /sandbox/params.json) ━━━\n` +
      `The platform injects a JSON file at /sandbox/params.json containing user-chosen parameters.\n` +
      `Your run.py MUST read this file and apply these parameters to the inference:\n\n` +
      `  import json, os\n` +
      `  params = {}\n` +
      `  if os.path.exists("/sandbox/params.json"):\n` +
      `      try:\n` +
      `          with open("/sandbox/params.json", "r") as f:\n` +
      `              params = json.load(f)\n` +
      `      except Exception:\n` +
      `          pass\n\n` +
      `Parameters defined for this model:\n` +
      modelParams.map(p => {
        if (p.type === "select") {
          const opts = (p.options || []).map(o => o.value).join(" | ");
          return `• ${p.name} (select)  — options: ${opts}  — default: ${p.default ?? "(first option)"}\n  Usage: ${p.name}_value = params.get("${p.name}", "${p.default ?? ""}")\n  → Use this to ${p.description || `select the ${p.label}`}`;
        } else if (p.type === "number") {
          return `• ${p.name} (number)  — range: ${p.min ?? "∞"} to ${p.max ?? "∞"}  — default: ${p.default ?? 0}\n  Usage: ${p.name}_value = float(params.get("${p.name}", ${p.default ?? 0}))\n  → ${p.description || `Controls ${p.label}`}`;
        } else if (p.type === "boolean") {
          return `• ${p.name} (boolean)  — default: ${p.default ?? false}\n  Usage: ${p.name}_value = bool(params.get("${p.name}", ${p.default ? "True" : "False"}))\n  → ${p.description || `Toggle ${p.label} on/off`}`;
        } else {
          return `• ${p.name} (text)  — default: "${p.default ?? ""}"\n  Usage: ${p.name}_value = str(params.get("${p.name}", "${p.default ?? ""}"))\n  → ${p.description || `Custom text for ${p.label}`}`;
        }
      }).join("\n")
    : "";

  return `I want to Dockerize and deploy an AI model to a sandboxed execution platform. Generate a complete, production-ready Dockerfile AND inference script (run.py) for my model, strictly following the platform rules below.

━━━ PLATFORM RULES – MANDATORY (do NOT break these) ━━━
• Input  : a plain-text file at /sandbox/input.txt (read-only) — the user's prompt or request
• Output : write ALL result files inside /sandbox/output/ — the platform scans this folder
• Params : a JSON file at /sandbox/params.json — ALWAYS read this, even if empty, to get user-chosen settings
• The container MUST EXIT cleanly when done — do NOT start any server or blocking loop
• No internet at runtime (--network=none) — pre-download ALL model weights during the Docker BUILD step
• Do NOT read from stdin — never use Python's input()
• Always run: os.makedirs("/sandbox/output", exist_ok=True) before writing any output file

━━━ MY MODEL – FILLED IN FROM FORM ━━━
• Model name          : ${modelName}
• Task / category     : ${task}
• Description         : ${desc}
• Tech stack / libs   : ${techStack}
• Accepts input types : ${inputs}
• Produces outputs    : ${outputs}
• Output file format  : ${outputFormats}${paramsSection}

━━━ INPUT HANDLING SPECIFICS ━━━
${inputNotes}

━━━ EXAMPLE I/O (from form) ━━━
Example input  : ${exampleIn}
Expected output: ${exampleOut}

━━━ WHAT TO GENERATE ━━━

1. Dockerfile
   - Choose the right base image for the tech stack above (e.g. python:3.11-slim, pytorch/pytorch, nvidia/cuda)
   - Install all required OS packages and Python dependencies
   - Pre-download / pre-cache model weights during BUILD (not at runtime):
       RUN python -c "import your_library; your_library.load('checkpoint')"
   - COPY run.py into the image
   - Set CMD ["python", "/app/run.py"]

2. run.py  (inference entry point)
   - Handle the input type(s): ${inputs}
   - Run inference using: ${techStack}
   - Write result to /sandbox/output/result.[correct extension for: ${outputs}]
   - Print a one-line status to stdout (e.g. "Done. Output written to /sandbox/output/result.txt")
   - Exit with code 0 on success, non-zero on error
   - Wrap everything in try/except so the container never hangs silently

3. Local test commands (runs on developer's machine):
   docker build -t mymodel:latest .
   mkdir -p test/sandbox/output && echo "${exampleIn.replace(/"/g, '\\"').slice(0, 80)}" > test/sandbox/input.txt
   docker run --rm -v "%cd%/test:/sandbox" mymodel:latest   # Windows
   docker run --rm -v "$(pwd)/test:/sandbox" mymodel:latest  # Mac/Linux
   docker save mymodel:latest -o mymodel.tar                  # export for upload

Generate clean, well-commented, production-ready code with proper error handling.`;
}

export default function DeveloperPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [models, setModels] = useState<AIModel[]>([]);
  const [history, setHistory] = useState<UploadHistoryRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [activeTab, setActiveTab] = useState<TabKey>("models");
  const [expandedHistory, setExpandedHistory] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [showDockerGuide, setShowDockerGuide] = useState(false);
  const [copiedPrompt, setCopiedPrompt] = useState(false);
  const [modelParams, setModelParams] = useState<ModelParam[]>([]);
  const [form, setForm] = useState({
    name: "", short_description: "", description: "",
    category: "nlp" as ModelCategory, price: 0,
    tags: "", tech_stack: "", license_type: "Commercial",
    version: "1.0.0", free_trial_limit: 5,
    example_input: "", example_output: "",
    input_types: [] as string[],
    output_types: [] as string[],
  });

  /* ── Param builder helpers ──────────────────────────────── */
  const addParam = () =>
    setModelParams((p) => [
      ...p,
      { name: "", label: "", type: "text", description: "", default: "" },
    ]);

  const removeParam = (i: number) =>
    setModelParams((p) => p.filter((_, idx) => idx !== i));

  const updateParam = (i: number, key: keyof ModelParam, val: any) =>
    setModelParams((p) =>
      p.map((param, idx) => {
        if (idx !== i) return param;
        const updated = { ...param, [key]: val };
        // Reset options/default when switching type
        if (key === "type") {
          delete updated.options;
          updated.default = val === "boolean" ? false : val === "number" ? 0 : "";
        }
        return updated;
      })
    );

  const addOption = (i: number) =>
    setModelParams((p) =>
      p.map((param, idx) =>
        idx !== i
          ? param
          : { ...param, options: [...(param.options ?? []), { value: "", label: "" }] }
      )
    );

  const updateOption = (pi: number, oi: number, key: keyof ModelParamOption, val: string) =>
    setModelParams((p) =>
      p.map((param, idx) => {
        if (idx !== pi) return param;
        const opts = (param.options ?? []).map((o, oidx) =>
          oidx === oi ? { ...o, [key]: val } : o
        );
        return { ...param, options: opts };
      })
    );

  const removeOption = (pi: number, oi: number) =>
    setModelParams((p) =>
      p.map((param, idx) =>
        idx !== pi
          ? param
          : { ...param, options: (param.options ?? []).filter((_, oidx) => oidx !== oi) }
      )
    );

  useEffect(() => {
    loadFromStorage();
    const u = useAuthStore.getState().user;
    if (!u) { router.push("/auth/login"); return; }
    fetchModels();
    fetchHistory();
  }, []);

  const fetchModels = async () => {
    try {
      const { data } = await api.get("/developer/models");
      setModels(data);
    } catch { } finally {
      setLoading(false);
    }
  };

  const fetchHistory = async () => {
    try {
      const { data } = await api.get("/developer/upload-history");
      setHistory(data);
    } catch { }
  };

  const set = (k: string, v: any) => setForm((p) => ({ ...p, [k]: v }));

  const toggleType = (field: "input_types" | "output_types", value: string) =>
    setForm((p) => ({
      ...p,
      [field]: p[field].includes(value)
        ? p[field].filter((t) => t !== value)
        : [...p[field], value],
    }));

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      if (!file.name.toLowerCase().endsWith(".tar")) {
        toast("Please select a .tar file (exported with docker save)", "error");
        return;
      }
      if (file.size > 20_000_000_000) {
        toast("File too large (max 20 GB)", "error");
        return;
      }
      setSelectedFile(file);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      toast("Please select a Docker image (.tar)", "error");
      return;
    }
    setSubmitting(true);
    try {
      const formData = new FormData();
      formData.append("name", form.name);
      formData.append("short_description", form.short_description);
      formData.append("description", form.description);
      formData.append("category", form.category);
      formData.append("price", String(form.price));
      formData.append("license_type", form.license_type);
      formData.append("version", form.version);
      formData.append("free_trial_limit", String(form.free_trial_limit));
      formData.append("example_input", form.example_input);
      formData.append("example_output", form.example_output);
      formData.append(
        "tags",
        JSON.stringify(form.tags.split(",").map((t) => t.trim()).filter(Boolean))
      );
      formData.append(
        "tech_stack",
        JSON.stringify(form.tech_stack.split(",").map((t) => t.trim()).filter(Boolean))
      );
      formData.append("input_types", JSON.stringify(form.input_types));
      formData.append("output_types", JSON.stringify(form.output_types));
      // Serialize structured param builder state
      formData.append("model_params", JSON.stringify(modelParams));
      formData.append("image_tar", selectedFile);

      await api.post("/developer/models", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });

      toast("Model uploaded! Docker testing is in progress...", "success");
      setShowForm(false);
      setSelectedFile(null);
      setModelParams([]);
      if (fileInputRef.current) fileInputRef.current.value = "";
      fetchModels();
      setTimeout(fetchHistory, 2000);  // Allow background task to start
    } catch (e: any) {
      toast(e.response?.data?.detail || "Error submitting model", "error");
    } finally {
      setSubmitting(false);
    }
  };

  // Stats
  const totalRevenue = models.reduce((acc, m) => acc + m.total_revenue, 0);
  const totalDownloads = models.reduce((acc, m) => acc + m.total_downloads, 0);
  const avgRating = models.length ? models.reduce((acc, m) => acc + m.average_rating, 0) / models.length : 0;

  /* ── Upgrade prompt for plain users ──────────────────────── */
  if (user && user.role === "user") {
    return (
      <div className="pt-24 pb-20 min-h-screen flex items-center justify-center">
        <div className="max-w-md mx-auto px-4 text-center">
          <div className="w-20 h-20 rounded-2xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center mx-auto mb-6 shadow-xl shadow-brand-600/30">
            <Code2 className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-white mb-3">Developer Portal</h1>
          <p className="text-white/50 mb-2">
            Your account is registered as a <span className="text-white font-medium">user</span>.
          </p>
          <p className="text-white/40 text-sm mb-8">
            To upload and sell AI models, you need a <strong className="text-brand-300">developer</strong> or <strong className="text-red-400">admin</strong> account.
            Contact an admin to upgrade your account role.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center">
            <a href="/marketplace" className="btn-secondary py-2.5 px-6">Browse Models</a>
            <a href="/dashboard" className="btn-primary py-2.5 px-6">Go to Dashboard</a>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-6xl mx-auto px-4 sm:px-6">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-xs font-medium mb-3">
              <Code2 className="w-3 h-3" />
              Developer Portal
            </div>
            <h1 className="text-3xl font-bold text-white">My Models</h1>
            <p className="text-white/40 mt-1">Manage, publish, and monetize your AI models</p>
          </div>
          <button onClick={() => setShowForm(!showForm)} className="btn-primary">
            <Plus className="w-5 h-5" />
            Upload Model
          </button>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Total Models", value: models.length, icon: Bot, color: "text-brand-400" },
            { label: "Total Revenue", value: formatPrice(totalRevenue), icon: DollarSign, color: "text-emerald-400" },
            { label: "Downloads", value: formatNumber(totalDownloads), icon: Download, color: "text-blue-400" },
            { label: "Avg Rating", value: avgRating.toFixed(1), icon: Star, color: "text-amber-400" },
          ].map((s, i) => (
            <motion.div key={s.label} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.08 }} className="glass-card p-5">
              <s.icon className={`w-5 h-5 ${s.color} mb-3`} />
              <div className="text-2xl font-bold text-white">{s.value}</div>
              <div className="text-white/40 text-xs mt-0.5">{s.label}</div>
            </motion.div>
          ))}
        </div>

        {/* Upload Form */}
        <AnimatePresence>
          {showForm && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: "auto" }}
              exit={{ opacity: 0, height: 0 }}
              className="glass-card p-8 mb-8 overflow-hidden"
            >
              <h2 className="text-white font-semibold mb-6 flex items-center gap-2">
                <Upload className="w-5 h-5 text-brand-400" />
                Upload New Model
              </h2>
              <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Model Name *</label>
                  <input value={form.name} onChange={(e) => set("name", e.target.value)} required className="input" placeholder="My Awesome Model" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Category *</label>
                  <select value={form.category} onChange={(e) => set("category", e.target.value)} className="input">
                    {CATEGORIES.map((c) => (
                      <option key={c} value={c} className="bg-[#0f0f1a]">
                        {getCategoryIcon(c)} {c.toUpperCase()}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="md:col-span-2">
                  <label className="block text-sm text-white/50 mb-1.5">Short Description * (max 500 chars)</label>
                  <input value={form.short_description} onChange={(e) => set("short_description", e.target.value)} required maxLength={500} className="input" placeholder="What does your model do in one sentence?" />
                </div>
                <div className="md:col-span-2">
                  <label className="block text-sm text-white/50 mb-1.5">Full Description</label>
                  <textarea value={form.description} onChange={(e) => set("description", e.target.value)} rows={4} className="input resize-none" placeholder="Detailed description..." />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Price (USD) — 0 for free</label>
                  <input type="number" value={form.price} onChange={(e) => set("price", e.target.value)} min={0} step={0.01} className="input" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Version</label>
                  <input value={form.version} onChange={(e) => set("version", e.target.value)} className="input" placeholder="1.0.0" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Tags (comma-separated)</label>
                  <input value={form.tags} onChange={(e) => set("tags", e.target.value)} className="input" placeholder="gpt, text, summarization" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Tech Stack (comma-separated)</label>
                  <input value={form.tech_stack} onChange={(e) => set("tech_stack", e.target.value)} className="input" placeholder="PyTorch, CUDA, FastAPI" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Example Input</label>
                  <textarea value={form.example_input} onChange={(e) => set("example_input", e.target.value)} rows={2} className="input resize-none font-mono text-sm" placeholder="Sample input..." />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Example Output</label>
                  <textarea value={form.example_output} onChange={(e) => set("example_output", e.target.value)} rows={2} className="input resize-none font-mono text-sm" placeholder="Expected output..." />
                </div>

                {/* ─── Input / Output Types ─── */}
                <div className="md:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-5">
                  <div>
                    <label className="block text-sm text-white/50 mb-2">
                      Input Types <span className="text-white/30 text-xs">(what your model accepts)</span>
                    </label>
                    <div className="flex flex-wrap gap-2">
                      {IO_TYPES.map((t) => {
                        const active = form.input_types.includes(t.value);
                        return (
                          <button
                            type="button"
                            key={t.value}
                            onClick={() => toggleType("input_types", t.value)}
                            className={cn(
                              "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border transition-all duration-150",
                              active
                                ? "border-brand-500/60 bg-brand-500/15 text-brand-300"
                                : "border-white/10 bg-white/3 text-white/40 hover:border-white/20 hover:text-white/60"
                            )}
                          >
                            {t.icon}
                            {t.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm text-white/50 mb-2">
                      Output Types <span className="text-white/30 text-xs">(what your model produces)</span>
                    </label>
                    <div className="flex flex-wrap gap-2">
                      {IO_TYPES.map((t) => {
                        const active = form.output_types.includes(t.value);
                        return (
                          <button
                            type="button"
                            key={t.value}
                            onClick={() => toggleType("output_types", t.value)}
                            className={cn(
                              "flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border transition-all duration-150",
                              active
                                ? "border-purple-500/60 bg-purple-500/15 text-purple-300"
                                : "border-white/10 bg-white/3 text-white/40 hover:border-white/20 hover:text-white/60"
                            )}
                          >
                            {t.icon}
                            {t.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* ─── Model Parameters (interactive builder) ─── */}
                <div className="md:col-span-2">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <label className="text-white/60 text-xs uppercase tracking-wider font-medium block mb-0.5">
                        Model Parameters
                        <span className="text-white/30 text-xs normal-case ml-2">(optional)</span>
                      </label>
                      <p className="text-white/30 text-[11px]">
                        Define configurable settings users can adjust before running your model (e.g. voice, language, threshold).
                        Your container reads these from <code className="font-mono bg-white/5 px-1 rounded text-white/50">/sandbox/params.json</code>.
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={addParam}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/30 text-violet-300 text-xs font-medium hover:bg-violet-500/25 transition-all flex-shrink-0 ml-4"
                    >
                      <Plus className="w-3.5 h-3.5" />
                      Add Parameter
                    </button>
                  </div>

                  {modelParams.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-white/10 bg-white/2 py-8 text-center">
                      <Settings2 className="w-8 h-8 text-white/15 mx-auto mb-2" />
                      <p className="text-white/25 text-sm">No parameters defined — your model runs with fixed settings.</p>
                      <p className="text-white/15 text-xs mt-1">Click <span className="text-violet-400/60">+ Add Parameter</span> to let users customize the inference.</p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {modelParams.map((param, pi) => (
                        <div key={pi} className="rounded-xl border border-white/10 bg-white/3 p-4 space-y-3">
                          {/* Header row */}
                          <div className="flex items-center justify-between mb-1">
                            <span className="text-white/50 text-xs font-mono">Parameter #{pi + 1}</span>
                            <button
                              type="button"
                              onClick={() => removeParam(pi)}
                              className="text-red-400/60 hover:text-red-400 transition-colors p-1 rounded hover:bg-red-500/10"
                            >
                              <Trash2 className="w-3.5 h-3.5" />
                            </button>
                          </div>

                          {/* Row 1: name / label / type */}
                          <div className="grid grid-cols-3 gap-3">
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Internal Name *</label>
                              <input
                                type="text"
                                placeholder="e.g. speaker"
                                value={param.name}
                                onChange={(e) => updateParam(pi, "name", e.target.value)}
                                className="input text-sm w-full"
                              />
                            </div>
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Display Label *</label>
                              <input
                                type="text"
                                placeholder="e.g. Voice"
                                value={param.label}
                                onChange={(e) => updateParam(pi, "label", e.target.value)}
                                className="input text-sm w-full"
                              />
                            </div>
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Type</label>
                              <select
                                value={param.type}
                                onChange={(e) => updateParam(pi, "type", e.target.value as ModelParam["type"])}
                                className="input text-sm w-full"
                              >
                                <option value="select">Dropdown (select)</option>
                                <option value="text">Text input</option>
                                <option value="number">Number input</option>
                                <option value="boolean">Toggle (on/off)</option>
                              </select>
                            </div>
                          </div>

                          {/* Row 2: description / default */}
                          <div className="grid grid-cols-2 gap-3">
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Description</label>
                              <input
                                type="text"
                                placeholder="Explain what this parameter does"
                                value={param.description ?? ""}
                                onChange={(e) => updateParam(pi, "description", e.target.value)}
                                className="input text-sm w-full"
                              />
                            </div>
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">
                                Default Value
                              </label>
                              {param.type === "boolean" ? (
                                <select
                                  value={String(param.default ?? false)}
                                  onChange={(e) => updateParam(pi, "default", e.target.value === "true")}
                                  className="input text-sm w-full"
                                >
                                  <option value="false">Off (false)</option>
                                  <option value="true">On (true)</option>
                                </select>
                              ) : param.type === "number" ? (
                                <input
                                  type="number"
                                  placeholder="e.g. 1"
                                  value={String(param.default ?? "")}
                                  onChange={(e) => updateParam(pi, "default", Number(e.target.value))}
                                  className="input text-sm w-full"
                                />
                              ) : (
                                <input
                                  type="text"
                                  placeholder={param.type === "select" ? "e.g. default" : "default text…"}
                                  value={String(param.default ?? "")}
                                  onChange={(e) => updateParam(pi, "default", e.target.value)}
                                  className="input text-sm w-full"
                                />
                              )}
                            </div>
                          </div>

                          {/* Number extras */}
                          {param.type === "number" && (
                            <div className="grid grid-cols-3 gap-3">
                              <div>
                                <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Min</label>
                                <input type="number" placeholder="e.g. 0" value={param.min ?? ""} onChange={(e) => updateParam(pi, "min", Number(e.target.value))} className="input text-sm w-full" />
                              </div>
                              <div>
                                <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Max</label>
                                <input type="number" placeholder="e.g. 100" value={param.max ?? ""} onChange={(e) => updateParam(pi, "max", Number(e.target.value))} className="input text-sm w-full" />
                              </div>
                              <div>
                                <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Step</label>
                                <input type="number" placeholder="e.g. 1" value={param.step ?? ""} onChange={(e) => updateParam(pi, "step", Number(e.target.value))} className="input text-sm w-full" />
                              </div>
                            </div>
                          )}

                          {/* Select options */}
                          {param.type === "select" && (
                            <div>
                              <div className="flex items-center justify-between mb-2">
                                <label className="text-white/40 text-[10px] uppercase tracking-wider">Dropdown Options</label>
                                <button
                                  type="button"
                                  onClick={() => addOption(pi)}
                                  className="flex items-center gap-1 text-[11px] text-violet-400/70 hover:text-violet-300 transition-colors"
                                >
                                  <Plus className="w-3 h-3" /> Add Option
                                </button>
                              </div>

                              {/* Quick-add from comma-separated list */}
                              <div className="mb-3">
                                <div className="flex gap-2">
                                  <input
                                    type="text"
                                    placeholder="Quick add: Jon, Lea, Gary, Jenna, Mike, Laura"
                                    id={`quick-add-${pi}`}
                                    className="input text-xs flex-1"
                                    onKeyDown={(e) => {
                                      if (e.key === "Enter") {
                                        e.preventDefault();
                                        const input = e.currentTarget;
                                        const val = input.value.trim();
                                        if (!val) return;
                                        const items = val.split(",").map((s) => s.trim()).filter(Boolean);
                                        setModelParams((p) =>
                                          p.map((param, idx) => {
                                            if (idx !== pi) return param;
                                            const existing = param.options ?? [];
                                            const newOpts = items.map((item) => ({
                                              value: item.toLowerCase().replace(/\s+/g, "_"),
                                              label: item,
                                            }));
                                            return { ...param, options: [...existing, ...newOpts] };
                                          })
                                        );
                                        input.value = "";
                                      }
                                    }}
                                  />
                                  <button
                                    type="button"
                                    onClick={() => {
                                      const input = document.getElementById(`quick-add-${pi}`) as HTMLInputElement;
                                      if (!input) return;
                                      const val = input.value.trim();
                                      if (!val) return;
                                      const items = val.split(",").map((s) => s.trim()).filter(Boolean);
                                      setModelParams((p) =>
                                        p.map((param, idx) => {
                                          if (idx !== pi) return param;
                                          const existing = param.options ?? [];
                                          const newOpts = items.map((item) => ({
                                            value: item.toLowerCase().replace(/\s+/g, "_"),
                                            label: item,
                                          }));
                                          return { ...param, options: [...existing, ...newOpts] };
                                        })
                                      );
                                      input.value = "";
                                    }}
                                    className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/30 text-violet-300 text-xs font-medium hover:bg-violet-500/25 transition-all flex-shrink-0"
                                  >
                                    <Plus className="w-3 h-3" /> Add All
                                  </button>
                                </div>
                                <p className="text-white/20 text-[10px] mt-1">Type comma-separated values and press Enter or click &quot;Add All&quot;</p>
                              </div>

                              {(param.options ?? []).length === 0 ? (
                                <p className="text-white/20 text-xs italic">No options yet — type a list above or click &quot;Add Option&quot;</p>
                              ) : (
                                <div className="space-y-2">
                                  {(param.options ?? []).map((opt, oi) => (
                                    <div key={oi} className="flex items-center gap-2">
                                      <input
                                        type="text"
                                        placeholder="value (e.g. male_1)"
                                        value={opt.value}
                                        onChange={(e) => updateOption(pi, oi, "value", e.target.value)}
                                        className="input text-xs flex-1 font-mono"
                                      />
                                      <input
                                        type="text"
                                        placeholder="label (e.g. Male Voice 1)"
                                        value={opt.label}
                                        onChange={(e) => updateOption(pi, oi, "label", e.target.value)}
                                        className="input text-xs flex-1"
                                      />
                                      <button
                                        type="button"
                                        onClick={() => removeOption(pi, oi)}
                                        className="text-red-400/50 hover:text-red-400 transition-colors p-1.5 rounded hover:bg-red-500/10 flex-shrink-0"
                                      >
                                        <Trash2 className="w-3 h-3" />
                                      </button>
                                    </div>
                                  ))}
                                </div>
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Tip: how container reads it */}
                  {modelParams.length > 0 && (
                    <div className="mt-3 rounded-lg bg-violet-500/5 border border-violet-500/15 px-4 py-2.5 text-xs text-violet-300/60 flex items-start gap-2">
                      <Info className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
                      <span>
                        At runtime, your container receives these as <code className="font-mono bg-white/5 px-1 rounded text-white/50">/sandbox/params.json</code> — read it with{" "}
                        <code className="font-mono bg-white/5 px-1 rounded text-white/50">json.load(open(&quot;/sandbox/params.json&quot;))</code> in Python.
                      </span>
                    </div>
                  )}
                </div>

                {/* ─── Dockerfile Guide ─── */}
                <div className="md:col-span-2">
                  <button
                    type="button"
                    onClick={() => setShowDockerGuide((v) => !v)}
                    className="w-full flex items-center justify-between px-4 py-3 rounded-xl border border-amber-500/20 bg-amber-500/5 hover:bg-amber-500/8 text-amber-300 text-sm font-medium transition-all"
                  >
                    <span className="flex items-center gap-2">
                      <Info className="w-4 h-4" />
                      How to prepare & upload your Docker image
                    </span>
                    <ChevronDown className={cn("w-4 h-4 transition-transform", showDockerGuide && "rotate-180")} />
                  </button>

                  <AnimatePresence>
                    {showDockerGuide && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        exit={{ opacity: 0, height: 0 }}
                        className="overflow-hidden"
                      >
                        <div className="mt-3 rounded-xl border border-white/8 bg-black/30 p-5 space-y-5 text-sm">

                          {/* New workflow: build locally, save, upload tar */}
                          <div className="p-4 rounded-xl bg-emerald-500/8 border border-emerald-500/20">
                            <h4 className="text-emerald-300 font-semibold mb-3 flex items-center gap-2">
                              <Info className="w-4 h-4 flex-shrink-0" />
                              You build it locally — we just run it
                            </h4>
                            <p className="text-white/60 leading-relaxed mb-4">
                              Instead of uploading source code for us to compile,{" "}
                              <strong className="text-white/90">you build the Docker image on your own machine</strong> (with all model weights baked in),
                              then export it as a <code className="text-white/80 bg-white/5 px-1 rounded">.tar</code> file and upload it here.
                              We load it with <code className="text-white/70 bg-white/5 px-1 rounded">docker load</code> and run a quick health check.
                            </p>
                            <div className="space-y-3">
                              {[
                                { n: "1", cmd: "docker build -t mymodel:latest .",          desc: "Build your image (downloads weights, installs deps — happens on your machine)" },
                                { n: "2", cmd: "docker run --rm mymodel:latest",             desc: "Test it locally to make sure it follows the I/O protocol below" },
                                { n: "3", cmd: "docker save mymodel:latest -o mymodel.tar", desc: "Export the final image to a .tar file (can be several GB — that is normal)" },
                                { n: "4", cmd: "Upload mymodel.tar ↓",                       desc: "Use the file picker below — we docker load it and verify it starts correctly" },
                              ].map((s) => (
                                <div key={s.n} className="flex items-start gap-3">
                                  <span className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-300 text-xs flex items-center justify-center font-bold flex-shrink-0 mt-0.5">{s.n}</span>
                                  <div>
                                    <code className="text-emerald-200 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">{s.cmd}</code>
                                    <p className="text-white/40 text-xs mt-0.5">{s.desc}</p>
                                  </div>
                                </div>
                              ))}
                            </div>
                            <p className="text-white/40 text-xs mt-4 pt-3 border-t border-white/5">
                              💡 The .tar file holds your complete image with all weights — it is expected to be large.
                              Max upload size: <strong className="text-white/60">20 GB</strong>.
                            </p>
                          </div>

                          {/* Parameters */}
                          <div className="p-4 rounded-xl bg-amber-500/8 border border-amber-500/20">
                            <h4 className="text-amber-300 font-semibold mb-3 flex items-center gap-2">
                              <Settings2 className="w-4 h-4 flex-shrink-0" />
                              Handling Model Parameters
                            </h4>
                            <p className="text-white/55 text-xs leading-relaxed mb-3">
                              When users run your model they can set parameters (e.g. speaker voice, temperature, language).
                              The platform writes these to <code className="text-amber-200/80 bg-black/30 px-1 rounded">/sandbox/params.json</code> before starting your container.
                              Your <code className="text-white/70 bg-black/30 px-1 rounded">run.py</code> must read this file and apply the values.
                            </p>
                            <div className="rounded-lg bg-black/40 border border-white/8 p-3 font-mono text-xs leading-relaxed space-y-0.5 overflow-x-auto">
                              <p className="text-amber-300/80"># ── Read params (always include this block) ──────────────────</p>
                              <p className="text-white/60">import json, os</p>
                              <p className="text-white/60">params = {"{}"}</p>
                              <p className="text-white/60">if os.path.exists(<span className="text-green-300/80">"/sandbox/params.json"</span>):</p>
                              <p className="text-white/60">&nbsp;&nbsp;&nbsp;&nbsp;try:</p>
                              <p className="text-white/60">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;with open(<span className="text-green-300/80">"/sandbox/params.json"</span>) as f:</p>
                              <p className="text-white/60">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;params = json.load(f)</p>
                              <p className="text-white/60">&nbsp;&nbsp;&nbsp;&nbsp;except Exception:</p>
                              <p className="text-white/60">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;pass</p>
                              <p className="text-white/30 mt-2"># Example — a select param (like speaker voice):</p>
                              <p className="text-white/60">speaker = params.get(<span className="text-green-300/80">"speaker"</span>, <span className="text-amber-300/80">"default"</span>)</p>
                              <p className="text-white/30"># Example — a number param (like temperature):</p>
                              <p className="text-white/60">temperature = float(params.get(<span className="text-green-300/80">"temperature"</span>, <span className="text-blue-300/80">0.7</span>))</p>
                            </div>
                            <p className="text-white/30 text-xs mt-3">
                              💡 Define your parameters in the <span className="text-amber-300/70">Model Parameters</span> section above — the AI prompt generator will automatically include the correct code for each one.
                            </p>
                          </div>

                          {/* Protocol */}
                          <div>
                            <h4 className="text-white font-semibold mb-2 flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-brand-500/20 text-brand-300 text-xs flex items-center justify-center font-bold">1</span>
                              The I/O Protocol
                            </h4>
                            <p className="text-white/50 mb-3 leading-relaxed">
                              The platform runs your container in a sandboxed environment. Your container <strong className="text-white/80">must read its input</strong> from a file and <strong className="text-white/80">write its output</strong> to a directory — no network or stdin.
                            </p>
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                              <div className="p-3 rounded-lg bg-brand-500/8 border border-brand-500/15">
                                <p className="text-brand-300 text-xs font-semibold uppercase tracking-wider mb-1">📥 Input</p>
                                <code className="text-white/70 text-xs font-mono">/sandbox/input.txt</code>
                                <p className="text-white/40 text-xs mt-1">Plain text — the user's prompt or query</p>
                              </div>
                              <div className="p-3 rounded-lg bg-purple-500/8 border border-purple-500/15">
                                <p className="text-purple-300 text-xs font-semibold uppercase tracking-wider mb-1">📤 Output directory</p>
                                <code className="text-white/70 text-xs font-mono">/sandbox/output/</code>
                                <p className="text-white/40 text-xs mt-1">Write one or more output files here</p>
                              </div>
                            </div>
                          </div>

                          {/* Output file formats */}
                          <div>
                            <h4 className="text-white font-semibold mb-2 flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-brand-500/20 text-brand-300 text-xs flex items-center justify-center font-bold">2</span>
                              Supported Output Formats
                            </h4>
                            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                              {[
                                { type: "Text",       files: "result.txt",                       color: "text-blue-300",   bg: "bg-blue-500/8 border-blue-500/15" },
                                { type: "Image",      files: ".png  .jpg  .jpeg  .webp",         color: "text-green-300",  bg: "bg-green-500/8 border-green-500/15" },
                                { type: "Audio",      files: ".wav  .mp3  .ogg  .flac",          color: "text-pink-300",   bg: "bg-pink-500/8 border-pink-500/15" },
                                { type: "Excel/CSV",  files: ".xlsx  .xls  .csv",                color: "text-emerald-300",bg: "bg-emerald-500/8 border-emerald-500/15" },
                                { type: "Video",      files: ".mp4  .webm  .avi",                color: "text-orange-300", bg: "bg-orange-500/8 border-orange-500/15" },
                                { type: "PDF",        files: ".pdf",                             color: "text-red-300",    bg: "bg-red-500/8 border-red-500/15" },
                              ].map((row) => (
                                <div key={row.type} className={`p-2.5 rounded-lg border ${row.bg} flex items-center gap-2`}>
                                  <span className={`text-xs font-semibold w-20 flex-shrink-0 ${row.color}`}>{row.type}</span>
                                  <code className="text-white/50 text-xs font-mono">{row.files}</code>
                                </div>
                              ))}
                            </div>
                            <p className="text-white/30 text-xs mt-2">The platform auto-detects the output type from the file extension.</p>
                          </div>

                          {/* Rules */}
                          <div>
                            <h4 className="text-white font-semibold mb-2 flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-brand-500/20 text-brand-300 text-xs flex items-center justify-center font-bold">3</span>
                              Key Rules
                            </h4>
                            <ul className="space-y-1.5">
                              {[
                                ["✅", "Container must exit on its own", "Do NOT run a server (no Flask/FastAPI listen loop)"],
                                ["✅", "Create the output dir", "Always run: mkdir -p /sandbox/output"],
                                ["✅", "Read /sandbox/input.txt", "Content is the user's plain-text prompt"],
                                ["✅", "Write output files", "Save results to /sandbox/output/filename.ext"],
                                ["❌", "No internet access", "The container runs without network"],
                                ["❌", "No stdin", "Do not use input() or read from stdin"],
                              ].map(([icon, rule, detail]) => (
                                <li key={rule} className="flex items-start gap-2 text-xs">
                                  <span className="flex-shrink-0 w-4">{icon}</span>
                                  <div>
                                    <span className="text-white/70 font-medium">{rule}</span>
                                    <span className="text-white/30 ml-1">— {detail}</span>
                                  </div>
                                </li>
                              ))}
                            </ul>
                          </div>

                          {/* ─── AI Agent Prompt ─── */}
                          <div className="p-4 rounded-xl bg-violet-500/8 border border-violet-500/25">
                            <div className="flex items-start justify-between gap-3 mb-3">
                              <h4 className="text-violet-300 font-semibold flex items-center gap-2">
                                <Bot className="w-4 h-4 flex-shrink-0" />
                                Generate your Dockerfile with AI
                              </h4>
                              <button
                                type="button"
                                onClick={() => {
                                  navigator.clipboard.writeText(buildDockerPrompt(form, modelParams));
                                  setCopiedPrompt(true);
                                  setTimeout(() => setCopiedPrompt(false), 2500);
                                }}
                                className={cn(
                                  "flex-shrink-0 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all",
                                  copiedPrompt
                                    ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                                    : "bg-violet-500/20 text-violet-300 border border-violet-500/30 hover:bg-violet-500/30"
                                )}
                              >
                                {copiedPrompt
                                  ? <><ClipboardCheck className="w-3.5 h-3.5" />Copied!</>
                                  : <><Copy className="w-3.5 h-3.5" />Copy Prompt</>
                                }
                              </button>
                            </div>

                            <p className="text-white/50 text-xs leading-relaxed mb-3">
                              The prompt is <strong className="text-violet-300">auto-filled with your form data</strong> (name, category, input/output types, tech stack, examples).
                              Paste it into <strong className="text-white/70">GitHub Copilot Chat</strong>,{" "}
                              <strong className="text-white/70">Cursor</strong>, <strong className="text-white/70">ChatGPT</strong>, or any AI assistant — it will generate a ready-to-build Dockerfile + run.py.
                            </p>

                            {/* Live preview of what will be copied */}
                            <div className="rounded-lg bg-black/40 border border-white/8 p-3 font-mono text-xs leading-relaxed overflow-x-auto space-y-0.5 select-all cursor-text">
                              <p className="text-violet-200/80 font-semibold">I want to Dockerize an AI model for a sandboxed platform...</p>
                              <p className="text-white/25">━━━ PLATFORM RULES ━━━</p>
                              <p className="text-white/40">• Input  : <span className="text-brand-300/70">/sandbox/input.txt</span>  (user prompt)</p>
                              <p className="text-white/40">• Output : <span className="text-purple-300/70">/sandbox/output/</span>  (result files)</p>
                              <p className="text-white/40">• Container MUST EXIT — no servers or loops</p>
                              <p className="text-white/25 mt-1">━━━ MY MODEL ━━━</p>
                              <p className="text-white/40">• Name      : <span className={form.name ? "text-emerald-300/80" : "text-amber-300/50"}>{form.name || "[fill in Model Name above]"}</span></p>
                              <p className="text-white/40">• Task      : <span className={form.category ? "text-emerald-300/80" : "text-amber-300/50"}>{CATEGORY_TASK[form.category] ?? "general AI task"}</span></p>
                              <p className="text-white/40">• Tech      : <span className={form.tech_stack ? "text-emerald-300/80" : "text-amber-300/50"}>{form.tech_stack || "[fill in Tech Stack above]"}</span></p>
                              <p className="text-white/40">• Accepts  : <span className={form.input_types.length  ? "text-brand-300/80"  : "text-amber-300/50"}>{form.input_types.length  ? form.input_types.join(", ")  : "[select Input Types above ↑]"}</span></p>
                              <p className="text-white/40">• Outputs  : <span className={form.output_types.length ? "text-purple-300/80" : "text-amber-300/50"}>{form.output_types.length ? form.output_types.join(", ") : "[select Output Types above ↑]"}</span></p>
                              {modelParams.length > 0 && (
                                <>
                                  <p className="text-white/25 mt-1">━━━ PARAMETERS (params.json) ━━━</p>
                                  {modelParams.map(p => (
                                    <p key={p.name} className="text-white/40">• {p.name} <span className="text-white/20">({p.type})</span>{p.type === "select" && p.options ? <span className="text-amber-300/60"> → {(p.options).map(o => o.value).join(" | ")}</span> : p.type === "number" ? <span className="text-blue-300/60"> → {p.min ?? "∞"}–{p.max ?? "∞"}, default {String(p.default ?? 0)}</span> : <span className="text-white/30"> → default: "{String(p.default ?? "")}"</span>}</p>
                                  ))}
                                </>
                              )}
                              <p className="text-white/20 mt-1 italic">… full prompt copied to clipboard (includes Dockerfile + run.py instructions with params handling)</p>
                            </div>

                            <div className="flex flex-wrap gap-2 mt-3">
                              {["GitHub Copilot Chat", "Cursor AI", "ChatGPT", "Claude", "Gemini"].map((tool) => (
                                <span key={tool} className="text-xs px-2 py-0.5 rounded-full bg-violet-500/10 text-violet-300/70 border border-violet-500/15">{tool}</span>
                              ))}
                            </div>
                          </div>

                          {/* Local build example */}
                          <div>
                            <h4 className="text-white font-semibold mb-2 flex items-center gap-2">
                              <span className="w-5 h-5 rounded-full bg-brand-500/20 text-brand-300 text-xs flex items-center justify-center font-bold">4</span>
                              Example — Build, Test &amp; Export
                            </h4>
                            <p className="text-white/40 text-xs mb-3">Write a Dockerfile on your machine that follows the I/O protocol, then build and export it:</p>
                            <pre className="bg-black/50 border border-white/8 rounded-lg p-4 text-xs text-white/60 font-mono overflow-x-auto whitespace-pre leading-relaxed">{`# syntax=docker/dockerfile:1
FROM python:3.11-slim

# Install your dependencies (on YOUR machine during build)
RUN pip install --no-cache-dir transformers torch

# Inline your inference script
COPY <<'EOF' /app/run.py
import os
from transformers import pipeline

with open("/sandbox/input.txt") as f:
    user_input = f.read().strip()

model = pipeline("sentiment-analysis")
result = model(user_input)[0]

os.makedirs("/sandbox/output", exist_ok=True)
with open("/sandbox/output/result.txt", "w") as f:
    f.write(f"Label: {result['label']}\\nScore: {result['score']:.4f}")
EOF

CMD ["python", "/app/run.py"]`}</pre>
                            <div className="mt-3 p-3 rounded-lg bg-white/3 border border-white/8 space-y-1.5 text-xs">
                              <p className="text-white/40">Then in your terminal <span className="text-white/25">(these run on your machine — not the server)</span>:</p>
                              <code className="block text-emerald-300 font-mono">docker build -t mymodel:latest .</code>
                              <code className="block text-emerald-300 font-mono">docker run --rm mymodel:latest  <span className="text-white/30"># verify it works</span></code>
                              <code className="block text-emerald-300 font-mono">docker save mymodel:latest -o mymodel.tar</code>
                              <p className="text-white/40 pt-1">Upload <span className="text-white/60 font-medium">mymodel.tar</span> below ↓</p>
                            </div>
                          </div>

                        </div>
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>

                {/* ─── Docker Image Upload ─── */}
                <div className="md:col-span-2">
                  <label className="block text-sm text-white/50 mb-1.5">
                    <span className="flex items-center gap-1.5">
                      <FileText className="w-3.5 h-3.5" />
                      Pre-built Docker Image <span className="text-white/30">(.tar file — your full image with model weights baked in) *</span>
                    </span>
                  </label>
                  <div
                    onClick={() => fileInputRef.current?.click()}
                    className={cn(
                      "relative cursor-pointer border-2 border-dashed rounded-xl p-6 text-center transition-all duration-200",
                      selectedFile
                        ? "border-brand-500/40 bg-brand-500/5"
                        : "border-white/10 hover:border-white/20 bg-white/2 hover:bg-white/3"
                    )}
                  >
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".tar,application/x-tar"
                      onChange={handleFileChange}
                      className="hidden"
                    />
                    {selectedFile ? (
                      <div className="flex items-center justify-center gap-3">
                        <div className="w-10 h-10 rounded-lg bg-brand-500/20 flex items-center justify-center">
                          <FileText className="w-5 h-5 text-brand-400" />
                        </div>
                        <div className="text-left">
                          <p className="text-white font-medium text-sm">{selectedFile.name}</p>
                          <p className="text-white/40 text-xs">{(selectedFile.size / 1024).toFixed(1)} KB • Click to change</p>
                        </div>
                      </div>
                    ) : (
                      <>
                        <Upload className="w-8 h-8 text-white/20 mx-auto mb-2" />
                        <p className="text-white/50 text-sm">Click to select your pre-built Docker image</p>
                        <p className="text-white/30 text-xs mt-1">
                          A <code className="text-white/50">.tar</code> file containing your full Docker image with all model weights included · Max 20 GB
                        </p>
                      </>
                    )}
                  </div>
                </div>

                <div className="md:col-span-2 flex gap-3 justify-end">
                  <button type="button" onClick={() => { setShowForm(false); setSelectedFile(null); }} className="btn-secondary py-2 px-5">Cancel</button>
                  <button type="submit" disabled={submitting} className="btn-primary">
                    {submitting ? (
                      <><Loader2 className="w-4 h-4 animate-spin" />Testing & Uploading...</>
                    ) : (
                      <><Upload className="w-4 h-4" />Submit for Docker Test</>
                    )}
                  </button>
                </div>
              </form>
            </motion.div>
          )}
        </AnimatePresence>

        {/* Tab Switcher */}
        <div className="flex gap-1 mb-6 p-1 bg-white/3 rounded-xl w-fit">
          {([
            { key: "models" as TabKey, label: "My Models", icon: Bot, count: models.length },
            { key: "history" as TabKey, label: "Upload History", icon: History, count: history.length },
          ]).map((tab) => (
            <button
              key={tab.key}
              onClick={() => { setActiveTab(tab.key); if (tab.key === "history") fetchHistory(); }}
              className={cn(
                "flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all",
                activeTab === tab.key
                  ? "bg-brand-500/20 text-brand-300"
                  : "text-white/50 hover:text-white/70 hover:bg-white/5"
              )}
            >
              <tab.icon className="w-4 h-4" />
              {tab.label}
              <span className="ml-1 text-xs px-1.5 py-0.5 rounded-full bg-white/5">{tab.count}</span>
            </button>
          ))}
        </div>

        {/* ─── Models Tab ─── */}
        {activeTab === "models" && (
          <div className="glass-card p-6">
            <h2 className="text-white font-semibold mb-5">All Models</h2>
            {loading ? (
              <div className="space-y-3">{[1, 2].map((i) => <div key={i} className="h-24 bg-white/3 rounded-xl animate-pulse" />)}</div>
            ) : models.length === 0 ? (
              <div className="text-center py-12">
                <Bot className="w-12 h-12 text-white/10 mx-auto mb-3" />
                <p className="text-white/40 mb-4">No models uploaded yet</p>
                <button onClick={() => setShowForm(true)} className="btn-primary py-2 px-4 text-sm">
                  <Plus className="w-4 h-4" />Upload Your First Model
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                {models.map((m) => (
                  <div key={m.id} className="p-4 rounded-xl bg-white/3 border border-white/5 hover:border-white/10 transition-all">
                    <div className="flex items-center gap-4">
                      <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-brand-600/30 to-purple-600/30 flex items-center justify-center text-xl flex-shrink-0">
                        {getCategoryIcon(m.category)}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 flex-wrap">
                          <h3 className="text-white font-medium">{m.name}</h3>
                          <span className={cn("badge border text-xs", getCategoryColor(m.category))}>{m.category}</span>
                          <span className="flex items-center gap-1 text-xs">
                            {STATUS_ICONS[m.status] || STATUS_ICONS.draft}
                            <span className="text-white/40 capitalize">{m.status}</span>
                          </span>
                        </div>
                        <p className="text-white/40 text-sm truncate">{m.short_description}</p>
                      </div>
                      <div className="text-right text-sm flex-shrink-0">
                        <p className="text-white font-medium">{formatPrice(m.price)}</p>
                        <p className="text-white/30 text-xs">{formatNumber(m.total_downloads)} DL</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* ─── Upload History Tab ─── */}
        {activeTab === "history" && (
          <div className="glass-card p-6">
            <h2 className="text-white font-semibold mb-5 flex items-center gap-2">
              <History className="w-5 h-5 text-brand-400" />
              Upload History
            </h2>
            {history.length === 0 ? (
              <div className="text-center py-12">
                <History className="w-12 h-12 text-white/10 mx-auto mb-3" />
                <p className="text-white/40">No upload history yet</p>
              </div>
            ) : (
              <div className="space-y-3">
                {history.map((h) => {
                  const statusInfo = UPLOAD_STATUS_LABELS[h.status] || { label: h.status, color: "text-white/40" };
                  const isExpanded = expandedHistory === h.id;
                  const hasErrors = h.error_list && h.error_list.length > 0;
                  return (
                    <motion.div
                      key={h.id}
                      initial={{ opacity: 0, y: 8 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="rounded-xl bg-white/3 border border-white/5 overflow-hidden"
                    >
                      <button
                        onClick={() => setExpandedHistory(isExpanded ? null : h.id)}
                        className="w-full p-4 flex items-center gap-4 text-left hover:bg-white/2 transition-all"
                      >
                        <div className="flex-shrink-0">
                          {STATUS_ICONS[h.status] || STATUS_ICONS.draft}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap">
                            <h3 className="text-white font-medium">{h.model_name}</h3>
                            <span className={cn("text-xs px-2 py-0.5 rounded-full border", statusInfo.color)}>
                              {statusInfo.label}
                            </span>
                          </div>
                          <p className="text-white/30 text-xs mt-0.5">
                            {h.created_at ? new Date(h.created_at).toLocaleString() : "—"}
                            {h.resolved_at && ` • Resolved: ${new Date(h.resolved_at).toLocaleString()}`}
                          </p>
                        </div>
                        {hasErrors && (
                          <span className="flex items-center gap-1 text-xs text-red-400">
                            <AlertTriangle className="w-3.5 h-3.5" />
                            {h.error_list.length} error{h.error_list.length > 1 ? "s" : ""}
                          </span>
                        )}
                        <ChevronDown className={cn("w-4 h-4 text-white/30 transition-transform", isExpanded && "rotate-180")} />
                      </button>

                      <AnimatePresence>
                        {isExpanded && (
                          <motion.div
                            initial={{ height: 0, opacity: 0 }}
                            animate={{ height: "auto", opacity: 1 }}
                            exit={{ height: 0, opacity: 0 }}
                            className="border-t border-white/5 overflow-hidden"
                          >
                            <div className="p-4 space-y-4">
                              {/* Error Summary */}
                              {h.error_summary && (
                                <div className="p-3 rounded-lg bg-red-500/5 border border-red-500/10">
                                  <p className="text-sm text-red-300">{h.error_summary}</p>
                                </div>
                              )}

                              {/* Error List */}
                              {hasErrors && (
                                <div>
                                  <h4 className="text-xs font-medium text-white/40 uppercase mb-2">Errors</h4>
                                  <div className="space-y-1.5 max-h-60 overflow-y-auto">
                                    {h.error_list.map((err, i) => (
                                      <div key={i} className="flex items-start gap-2 text-xs">
                                        <XCircle className="w-3.5 h-3.5 text-red-400 flex-shrink-0 mt-0.5" />
                                        <code className="text-red-300/80 break-all font-mono">{err}</code>
                                      </div>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* Build Log */}
                              {h.build_log && (
                                <div>
                                  <h4 className="text-xs font-medium text-white/40 uppercase mb-2">Build Log (excerpt)</h4>
                                  <pre className="text-xs text-white/40 bg-black/30 rounded-lg p-3 max-h-40 overflow-auto font-mono whitespace-pre-wrap">{h.build_log}</pre>
                                </div>
                              )}

                              {/* Run Log */}
                              {h.run_log && (
                                <div>
                                  <h4 className="text-xs font-medium text-white/40 uppercase mb-2">Run Log (excerpt)</h4>
                                  <pre className="text-xs text-white/40 bg-black/30 rounded-lg p-3 max-h-40 overflow-auto font-mono whitespace-pre-wrap">{h.run_log}</pre>
                                </div>
                              )}
                            </div>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </motion.div>
                  );
                })}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
