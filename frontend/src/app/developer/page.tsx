"use client";

import { useEffect, useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  Plus, Upload, TrendingUp, DollarSign, Star, Download,
  Clock, CheckCircle2, XCircle, Code2, Bot, ChevronRight,
  FileText, AlertTriangle, History, ChevronDown, Loader2,
  Image as ImageIcon, Headphones, Info, Copy, ClipboardCheck,
  Trash2, Settings2, ToggleLeft, Edit, Save, X, Tag, Calendar,
  Wallet, ArrowUpRight,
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
  { value: "audio", label: "Audio",      icon: <Headphones className="w-3.5 h-3.5" /> },
  { value: "csv",   label: "CSV",        icon: <FileText   className="w-3.5 h-3.5" /> },
  { value: "pdf",   label: "PDF",        icon: <FileText   className="w-3.5 h-3.5" /> },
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

function formatBytes(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  if (bytes < 1024 * 1024 * 1024) return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  return `${(bytes / (1024 * 1024 * 1024)).toFixed(2)} GB`;
}

const IO_OUTPUT_FORMATS: Record<string, string> = {
  text:  "plain text file (.txt)",
  image: "image file (.png or .jpg)",
  audio: "audio file (.wav or .mp3)",
  csv:   "CSV file (.csv)",
  pdf:   "PDF file (.pdf)",
};

const IO_INPUT_NOTES: Record<string, string> = {
  text:  "Read the user's plain-text prompt from /sandbox/input.txt",
  image: "Read the image path or base64 data from /sandbox/input.txt — the actual file may be at /sandbox/input_image.*",
  audio: "Read the audio file path from /sandbox/input.txt — the actual audio file may be at /sandbox/input_audio.*",
  csv:   "Read the CSV file path from /sandbox/input.txt — the file may be at /sandbox/input_data.csv",
  pdf:   "Read the PDF file path from /sandbox/input.txt — the file may be at /sandbox/input_document.pdf",
};

function buildDockerPrompt(form: {
  name: string; category: string; short_description: string;
  tech_stack: string; input_types: string[]; output_types: string[];
  example_input: string; example_output: string;
}, modelParams: ModelParam[]): string {
  const modelName    = form.name           || "[Your model name]";
  const task         = CATEGORY_TASK[form.category] ?? "general AI inference task";
  const desc         = form.short_description || "[no description provided]";
  const techStack    = form.tech_stack     || "[specify: e.g. PyTorch, HuggingFace Transformers, OpenCV, Whisper, TensorFlow, ONNX Runtime]";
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
      `Your script MUST read this file and apply these parameters to control the inference behavior:\n\n` +
      `Example params.json for a TTS model:\n` +
      `  {\n` +
      `    "voice": "speaker_a",\n` +
      `    "speed": 1.2,\n` +
      `    "use_denoiser": true\n` +
      `  }\n\n` +
      `Reading params.json (Python):\n` +
      `  import json, os\n` +
      `  params = {}\n` +
      `  if os.path.exists("/sandbox/params.json"):\n` +
      `      with open("/sandbox/params.json") as f:\n` +
      `          params = json.load(f)\n` +
      `  voice = params.get("voice", "default")\n\n` +
      `Reading params.json (Node.js):\n` +
      `  const fs = require('fs');\n` +
      `  let params = {};\n` +
      `  if (fs.existsSync('/sandbox/params.json'))\n` +
      `      params = JSON.parse(fs.readFileSync('/sandbox/params.json'));\n` +
      `  const voice = params.voice || 'default';\n\n` +
      `Parameters defined for this model:\n` +
      modelParams.map(p => {
        if (p.type === "select") {
          const opts = (p.options || []).map(o => o.value).join(" | ");
          return `• ${p.name} (select)  — options: ${opts}  — default: ${p.default ?? "(first option)"}\n  → ${p.description || `Select the ${p.label}`}\n  Example scenario: a TTS model with 5 voice options — the user picks a voice name, and it is passed as "${p.name}" so your code loads the correct voice model.`;
        } else if (p.type === "number") {
          return `• ${p.name} (number)  — range: ${p.min ?? "∞"} to ${p.max ?? "∞"}  — default: ${p.default ?? 0}\n  → ${p.description || `Controls ${p.label}`}\n  Example scenario: speech speed, temperature, top-k — the user sets a numeric value that tunes the model behavior.`;
        } else if (p.type === "boolean") {
          return `• ${p.name} (boolean)  — default: ${p.default ?? false}\n  → ${p.description || `Toggle ${p.label} on/off`}\n  Example scenario: enable/disable a denoiser, watermark, or post-processing step.`;
        } else {
          return `• ${p.name} (text)  — default: "${p.default ?? ""}"\n  → ${p.description || `Custom text for ${p.label}`}\n  Example scenario: a custom system prompt, a seed phrase, or a style descriptor passed as free text.`;
        }
      }).join("\n")
    : "";

  return `I want to Dockerize and deploy an AI model to a sandboxed execution platform. Generate a complete, production-ready Dockerfile AND inference script (run.py) for my model, strictly following the platform rules below.

━━━ THE PLATFORM IS LANGUAGE-AGNOSTIC ━━━
• You can use ANY programming language — Python, Node.js, R, Go, Java, Rust, C++, Julia, or any compiled binary.
• Choose the language that best fits your model and tech stack.
• The Dockerfile must install the runtime for your chosen language and set CMD to execute your script/binary.
• Examples of valid CMDs:
    CMD ["python", "/app/run.py"]          ← Python
    CMD ["node", "/app/server.js"]          ← Node.js
    CMD ["Rscript", "/app/run.R"]           ← R
    CMD ["/app/binary"]                     ← Go / Rust / C++ compiled binary
• Below, "run.py" is used as a placeholder — replace with your actual entry point.

━━━ HOW THE SANDBOX WORKS ━━━
The platform mounts a host folder into your container at /sandbox/. Before your container starts, the platform writes:
  • /sandbox/input.txt      — the user's input (plain text prompt or file reference paths)
  • /sandbox/params.json     — user-chosen settings as JSON (your model's parameters from the form above)

Your code must:
  1. Read /sandbox/input.txt to get the user's request
  2. Read /sandbox/params.json to get user-chosen parameter values
  3. Process the input using your model
  4. Write all result files to /sandbox/output/
  5. Exit cleanly when done

After your container exits, the platform scans /sandbox/output/ and returns any files found there to the user.

━━━ PLATFORM RULES – MANDATORY (do NOT break these) ━━━
• Input  : read /sandbox/input.txt — the user's prompt or request
• Output : write ALL result files inside /sandbox/output/ — the platform scans this folder
• Params : read /sandbox/params.json — user-chosen settings for your model
• The container MUST EXIT cleanly when done — do NOT start any server or blocking loop
• No internet at runtime (--network=none) — pre-download ALL model weights during the Docker BUILD step
• Do NOT read from stdin — never use interactive input()
• Create /sandbox/output/ if it doesn't exist before writing files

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
   - Choose the right base image for your tech stack (e.g. python:3.11-slim, node:20, r-base, golang:1.22, rust:latest, ubuntu:22.04 for binaries)
   - Install OS packages and language dependencies (pip install / npm install / apt-get install)
   - IMPORTANT for PyTorch: use --extra-index-url https://download.pytorch.org/whl/cpu to keep the image small (~200 MB vs 3+ GB with CUDA)
   - Pre-download / pre-cache model weights during BUILD, NOT at runtime:
       RUN python -c "from transformers import pipeline; pipeline('sentiment-analysis')"
       or equivalent in your language
   - COPY your inference script/binary into the image
   - Set CMD to execute your entry point

2. Inference script (run.py / server.js / run.R / main.go / binary)
   - Handle the input type(s): ${inputs}
   - Read params.json and apply each parameter to your model behavior
   - Run inference using: ${techStack}
   - Write result to /sandbox/output/result.[correct extension for: ${outputs}]
   - Print a one-line status to stdout (e.g. "Done. Output written to /sandbox/output/result.txt")
   - Exit with code 0 on success, non-zero on error
   - Wrap everything in try/catch or try/except so the container never hangs silently

3. Local test commands (runs on developer's machine):
   docker build -t mymodel:latest .
   mkdir -p test/sandbox/output && echo "${exampleIn.replace(/"/g, '\\"').slice(0, 80)}" > test/sandbox/input.txt
   echo '{}' > test/sandbox/params.json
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
  const [editingModelId, setEditingModelId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState<{
    name: string; short_description: string; description: string;
    category: ModelCategory; price: number;
    sale_price: number | null; sale_end: string;
    tags: string; tech_stack: string; version: string;
    license_type: string; free_trial_limit: number;
    input_types: string[]; output_types: string[];
    rental_options: { period: string; price: number }[];
  } | null>(null);
  const [saving, setSaving] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [csvTemplateFile, setCsvTemplateFile] = useState<File | null>(null);
  const [csvColumns, setCsvColumns] = useState<string[]>([]);
  const [showWithdraw, setShowWithdraw] = useState(false);
  const [balance, setBalance] = useState<any>(null);
  const [withdrawing, setWithdrawing] = useState(false);
  const [showDockerGuide, setShowDockerGuide] = useState(false);
  const [showAIPrompt, setShowAIPrompt] = useState(false);
  const [copiedPrompt, setCopiedPrompt] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadSpeed, setUploadSpeed] = useState(0); // bytes/s
  const [uploadedBytes, setUploadedBytes] = useState(0);
  const uploadStartRef = useRef<number | null>(null);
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
    fetchBalance();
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

  const handleEditModel = (m: AIModel) => {
    setEditingModelId(m.id);
    setEditForm({
      name: m.name,
      short_description: m.short_description,
      description: m.description || "",
      category: m.category,
      price: m.price,
      sale_price: m.sale_price || null,
      sale_end: m.sale_end || "",
      tags: m.tags.join(", "),
      tech_stack: m.tech_stack.join(", "),
      version: m.version,
      license_type: m.license_type,
      free_trial_limit: m.free_trial_limit,
      input_types: m.input_types || [],
      output_types: m.output_types || [],
      rental_options: m.rental_options || [],
    });
  };

  const handleCancelEdit = () => {
    setEditingModelId(null);
    setEditForm(null);
  };

  const handleSaveEdit = async () => {
    if (!editForm || !editingModelId) return;
    setSaving(true);
    try {
      await api.patch(`/developer/models/${editingModelId}`, {
        name: editForm.name,
        short_description: editForm.short_description,
        description: editForm.description,
        category: editForm.category,
        price: editForm.price,
        sale_price: editForm.sale_price || null,
        sale_end: editForm.sale_end || null,
        tags: editForm.tags.split(",").map((t: string) => t.trim()).filter(Boolean),
        tech_stack: editForm.tech_stack.split(",").map((t: string) => t.trim()).filter(Boolean),
        version: editForm.version,
        license_type: editForm.license_type,
        free_trial_limit: editForm.free_trial_limit,
        input_types: editForm.input_types,
        output_types: editForm.output_types,
        rental_options: editForm.rental_options,
      });
      toast("Model updated successfully", "success");
      handleCancelEdit();
      fetchModels();
    } catch (e: any) {
      toast(e.response?.data?.detail || "Failed to save", "error");
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteModel = async (modelId: string, modelName: string) => {
    if (!confirm(`Delete "${modelName}"? This cannot be undone.`)) return;
    try {
      await api.delete(`/developer/models/${modelId}`);
      toast("Model deleted", "info");
      fetchModels();
    } catch {
      toast("Failed to delete", "error");
    }
  };

  const fetchBalance = async () => {
    try {
      const { data } = await api.get("/developer/balance");
      setBalance(data);
    } catch {}
  };

  const handleWithdraw = async () => {
    setWithdrawing(true);
    try {
      const { data } = await api.post("/developer/withdraw");
      toast(data.message, "success");
      setShowWithdraw(false);
      fetchBalance();
    } catch (e: any) {
      toast(e.response?.data?.detail || "Withdrawal failed", "error");
    } finally {
      setWithdrawing(false);
    }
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

  const handleCsvTemplateChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setCsvTemplateFile(file);
    // Parse CSV to extract column names
    try {
      const text = await file.text();
      const lines = text.trim().split("\n");
      if (lines.length > 0) {
        const columns = lines[0].split(",").map((c) => c.trim().replace(/^"|"$/g, ""));
        setCsvColumns(columns);
      }
    } catch {
      setCsvColumns([]);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedFile) {
      toast("Please select a Docker image (.tar)", "error");
      return;
    }
    setSubmitting(true);
    setUploadProgress(0);
    setUploadSpeed(0);
    setUploadedBytes(0);
    uploadStartRef.current = Date.now();
    try {
      const allowedTypes = new Set(["text", "image", "audio", "csv", "pdf"]);
      const normalizedInputTypes = (form.input_types.length ? form.input_types : ["text"]).filter((t) => allowedTypes.has(t));
      const normalizedOutputTypes = (form.output_types.length ? form.output_types : ["text"]).filter((t) => allowedTypes.has(t));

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
      formData.append("input_types", JSON.stringify(normalizedInputTypes));
      formData.append("output_types", JSON.stringify(normalizedOutputTypes));
      // Serialize structured param builder state
      formData.append("model_params", JSON.stringify(modelParams));
      formData.append("image_tar", selectedFile);
      if (csvTemplateFile) {
        formData.append("csv_template", csvTemplateFile);
      }

      await api.post("/developer/models", formData, {
        headers: { "Content-Type": "multipart/form-data" },
        timeout: 0, // Disable timeout for large uploads
        onUploadProgress: (progressEvent) => {
          const { loaded, total } = progressEvent;
          if (total) {
            const pct = Math.round((loaded / total) * 100);
            setUploadProgress(pct);
            setUploadedBytes(loaded);
            const elapsed = (Date.now() - (uploadStartRef.current ?? Date.now())) / 1000;
            if (elapsed > 0.1) setUploadSpeed(loaded / elapsed);
          }
        },
      });

      toast("Model uploaded! Docker testing is in progress...", "success");
      setShowForm(false);
      setSelectedFile(null);
      setCsvTemplateFile(null);
      setCsvColumns([]);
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
  const dockerSystemPrompt = buildDockerPrompt(form, modelParams);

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

        {/* ─── Withdraw Button ─── */}
        {balance && balance.can_withdraw && (
          <div className="flex justify-end mb-4">
            <button
              onClick={() => setShowWithdraw(true)}
              className="flex items-center gap-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500/20 to-teal-500/20 border border-emerald-500/30 text-emerald-300 text-sm font-medium hover:from-emerald-500/30 hover:to-teal-500/30 transition-all"
            >
              <Wallet className="w-4 h-4" />
              Withdraw {formatPrice(balance.net_preview)} <ArrowUpRight className="w-3.5 h-3.5" />
            </button>
          </div>
        )}

        {/* ─── Withdraw Modal ─── */}
        <AnimatePresence>
          {showWithdraw && balance && (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 flex items-center justify-center p-4" onClick={() => setShowWithdraw(false)}>
              <motion.div initial={{ scale: 0.95, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.95, opacity: 0 }} className="bg-[#0a0a1a] border border-white/10 rounded-2xl p-8 max-w-md w-full shadow-2xl" onClick={(e) => e.stopPropagation()}>
                <div className="flex items-center justify-between mb-6">
                  <h2 className="text-white text-lg font-bold flex items-center gap-2">
                    <Wallet className="w-5 h-5 text-emerald-400" />
                    Withdraw Earnings
                  </h2>
                  <button onClick={() => setShowWithdraw(false)} className="p-1.5 rounded-lg hover:bg-white/5 text-white/40 hover:text-white">
                    <X className="w-5 h-5" />
                  </button>
                </div>

                <div className="space-y-4">
                  <div className="flex justify-between items-center py-2 border-b border-white/5">
                    <span className="text-white/50">Available Balance</span>
                    <span className="text-white font-semibold">{formatPrice(balance.available)}</span>
                  </div>
                  <div className="flex justify-between items-center py-2 border-b border-white/5">
                    <span className="text-white/50">Platform Fee ({balance.fee_rate}%)</span>
                    <span className="text-red-400">- {formatPrice(balance.fee_preview)}</span>
                  </div>
                  <div className="flex justify-between items-center py-3 bg-emerald-500/5 rounded-xl px-4 border border-emerald-500/10">
                    <span className="text-emerald-300 font-medium">You Receive</span>
                    <span className="text-emerald-300 font-bold text-lg">{formatPrice(balance.net_preview)}</span>
                  </div>

                  <p className="text-white/30 text-xs leading-relaxed">
                    The platform retains a {balance.fee_rate}% fee on withdrawals.
                    An admin will review your request and process the payment.
                  </p>

                  <div className="flex gap-3 pt-2">
                    <button onClick={() => setShowWithdraw(false)} className="flex-1 py-2.5 rounded-xl border border-white/10 text-white/50 hover:text-white hover:bg-white/5 transition-all text-sm">
                      Cancel
                    </button>
                    <button onClick={handleWithdraw} disabled={withdrawing} className="flex-1 py-2.5 rounded-xl bg-emerald-500/20 border border-emerald-500/30 text-emerald-300 hover:bg-emerald-500/30 transition-all text-sm font-medium disabled:opacity-50">
                      {withdrawing ? <><Loader2 className="w-4 h-4 animate-spin inline" /> Processing...</> : <>{'Confirm Withdrawal'}</>}
                    </button>
                  </div>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>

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

              {/* ─── Two big collapsible guides ───────────────────── */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
                {/* Guide 1: Acceptable Docker image */}
                <button
                  type="button"
                  onClick={() => setShowDockerGuide(!showDockerGuide)}
                  className={cn(
                    "flex items-center gap-4 p-4 rounded-xl border text-left transition-all",
                    showDockerGuide
                      ? "border-cyan-500/30 bg-cyan-500/8"
                      : "border-white/10 bg-white/3 hover:border-white/20 hover:bg-white/5"
                  )}
                >
                  <div className="w-10 h-10 rounded-xl bg-cyan-500/15 flex items-center justify-center flex-shrink-0">
                    <Info className="w-5 h-5 text-cyan-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-semibold">How to build an acceptable Docker image</p>
                    <p className="text-white/40 text-xs mt-0.5">I/O protocol, rules, supported formats, build & export steps</p>
                  </div>
                  <ChevronDown className={cn("w-5 h-5 text-white/30 flex-shrink-0 transition-transform", showDockerGuide && "rotate-180")} />
                </button>

                {/* Guide 2: AI Prompt */}
                <button
                  type="button"
                  onClick={() => setShowAIPrompt(!showAIPrompt)}
                  className={cn(
                    "flex items-center gap-4 p-4 rounded-xl border text-left transition-all",
                    showAIPrompt
                      ? "border-violet-500/30 bg-violet-500/8"
                      : "border-white/10 bg-white/3 hover:border-white/20 hover:bg-white/5"
                  )}
                >
                  <div className="w-10 h-10 rounded-xl bg-violet-500/15 flex items-center justify-center flex-shrink-0">
                    <Bot className="w-5 h-5 text-violet-400" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm font-semibold">Generate your Docker image with AI (Python)</p>
                    <p className="text-white/40 text-xs mt-0.5">Copy a system prompt to generate a Python Dockerfile + run.py instantly</p>
                  </div>
                  <ChevronDown className={cn("w-5 h-5 text-white/30 flex-shrink-0 transition-transform", showAIPrompt && "rotate-180")} />
                </button>
              </div>

              {/* Guide 1 content: Acceptable Docker image */}
              <AnimatePresence>
                {showDockerGuide && (
                  <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }} className="overflow-hidden">
                    <div className="rounded-xl border border-cyan-500/20 bg-cyan-500/5 p-6 mb-6 space-y-6">
                      {/* Language-agnostic notice */}
                      <div className="flex items-start gap-3 p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/20">
                        <div className="w-8 h-8 rounded-lg bg-emerald-500/15 flex items-center justify-center flex-shrink-0 mt-0.5">
                          <Info className="w-4 h-4 text-emerald-400" />
                        </div>
                        <div>
                          <p className="text-emerald-300 text-sm font-semibold">Any language works — Docker is the contract</p>
                          <p className="text-emerald-200/60 text-xs mt-1 leading-relaxed">
                            The sandbox protocol is <strong className="text-emerald-200/80">language-agnostic</strong>. 
                            The platform writes input to <code className="text-emerald-300/80 bg-emerald-500/10 px-1.5 py-0.5 rounded text-[11px] font-mono">/sandbox/input.txt</code>, 
                            your container processes it (in <strong className="text-emerald-200/80">any language</strong>), 
                            and writes results to <code className="text-emerald-300/80 bg-emerald-500/10 px-1.5 py-0.5 rounded text-[11px] font-mono">/sandbox/output/</code>. 
                            Python, Node.js, R, Go, Java, Rust, C++, Julia — you choose.
                            The examples below use Python (most common for AI/ML), but you can adapt them to any stack.
                          </p>
                        </div>
                      </div>

                      {/* Build steps — complete guide */}
                      <div>
                        <h4 className="text-cyan-300 font-semibold mb-3">Complete Setup Guide (step by step)</h4>
                        
                        <div className="space-y-4">
                          {/* Step 1: Project structure */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">1</span>
                              Create your project files
                            </p>
                            <div className="rounded-lg bg-black/40 border border-white/8 p-3 font-mono text-[11px] leading-relaxed space-y-0.5">
                              <p className="text-white/30">📁 mymodel/</p>
                              <p className="text-white/30">&nbsp;&nbsp;├── <span className="text-blue-300/80">Dockerfile</span>            <span className="text-white/25">— defines the image</span></p>
                              <p className="text-white/30">&nbsp;&nbsp;├── <span className="text-green-300/80">run.py</span>                <span className="text-white/25">— inference script (Python)</span></p>
                              <p className="text-white/30">&nbsp;&nbsp;└── <span className="text-yellow-300/80">requirements.txt</span>      <span className="text-white/25">— Python dependencies</span></p>
                              <p className="text-white/25 text-[10px] mt-1 ml-4">Also valid: server.js + package.json (Node), main.go + go.mod (Go), app.R (R), binary (C++/Rust)...</p>
                              <p className="text-white/25 text-[10px] ml-4">Pick the language & runtime that fits your model best.</p>
                            </div>
                          </div>

                          {/* Step 2: Dockerfile example */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">2</span>
                              Write your <span className="text-cyan-300">Dockerfile</span> <span className="text-white/25">(pick any language — examples below)</span>
                            </p>
                            <pre className="rounded-lg bg-black/50 border border-white/8 p-3 text-[11px] leading-relaxed font-mono overflow-x-auto whitespace-pre-wrap">
<span className="text-white/40"># —— Python example ——</span>
<span className="text-white/40">FROM python:3.11-slim</span>
<span className="text-white/40"># Use CPU-only PyTorch to keep the image small (~200 MB vs 3+ GB with CUDA)</span>
<span className="text-white/40">RUN pip install --no-cache-dir transformers torch --extra-index-url https://download.pytorch.org/whl/cpu</span>
<span className="text-white/40"># Pre-download model weights during BUILD (NOT at runtime — no internet in sandbox)</span>
<span className="text-white/40">RUN python -c "from transformers import pipeline; pipeline('sentiment-analysis')"</span>
<span className="text-white/40">COPY run.py /app/run.py</span>
<span className="text-white/40">WORKDIR /app</span>
<span className="text-emerald-300/80">CMD ["python", "/app/run.py"]</span>

<span className="text-white/25">{'\n'}</span>
<span className="text-white/40"># —— Node.js example ——</span>
<span className="text-white/40">FROM node:20-slim</span>
<span className="text-white/40">RUN npm install @xenova/transformers</span>
<span className="text-white/40">COPY server.js /app/server.js</span>
<span className="text-white/40">WORKDIR /app</span>
<span className="text-emerald-300/80">CMD ["node", "/app/server.js"]</span>

<span className="text-white/25">{'\n'}</span>
<span className="text-white/40"># —— Go compiled binary example ——</span>
<span className="text-white/40">FROM golang:1.22 AS build</span>
<span className="text-white/40">WORKDIR /src</span>
<span className="text-white/40">COPY go.mod go.sum ./</span>
<span className="text-white/40">RUN go mod download</span>
<span className="text-white/40">COPY main.go ./</span>
<span className="text-white/40">RUN CGO_ENABLED=0 go build -o /app/binary main.go</span>
<span className="text-white/40">FROM alpine:3.19</span>
<span className="text-white/40">COPY --from=build /app/binary /app/binary</span>
<span className="text-white/40">WORKDIR /app</span>
<span className="text-emerald-300/80">CMD ["/app/binary"]</span></pre>
                            <p className="text-white/30 text-[10px] mt-1">The only requirement: your CMD must read <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/input.txt</code>, read <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/params.json</code>, and write to <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/output/</code>.</p>
                          </div>

                          {/* Step 3: inference script — the I/O protocol */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">3</span>
                              Write your inference script <span className="text-white/25">(Python example — adapt to any language)</span>
                            </p>
                            <p className="text-white/35 text-[10px] mb-2">Your script receives input through the <strong className="text-white/55">/sandbox/</strong> folder. The platform writes the user's prompt to <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/input.txt</code> and any model parameters to <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/params.json</code>. Your job is to read these, run inference, and write results.</p>
                            <p className="text-white/35 text-[10px] mb-2">⚠️ <strong className="text-amber-300/80">Important rule:</strong> Do NOT use <code className="text-amber-300/80 bg-amber-500/10 px-1 rounded text-[10px]">input()</code> or read from stdin. The container runs headless with no terminal — all input comes from files.</p>
                            <pre className="rounded-lg bg-black/50 border border-white/8 p-3 text-[11px] leading-relaxed font-mono overflow-x-auto">
<span className="text-white/25">import os, json</span>

<span className="text-white/25"># 1. Read user input (always use encoding="utf-8")</span>
<span className="text-white/25">with open(</span><span className="text-green-300/80">"/sandbox/input.txt"</span><span className="text-white/25">, encoding=</span><span className="text-yellow-300/80">"utf-8"</span><span className="text-white/25">) as f:</span>
<span className="text-white/25">    text = f.read().strip()</span>

<span className="text-white/25"># 2. Read params (user-chosen settings)</span>
<span className="text-white/25">params = </span><span className="text-purple-300">{}</span>
<span className="text-white/25">if os.path.exists(</span><span className="text-green-300/80">"/sandbox/params.json"</span><span className="text-white/25">):</span>
<span className="text-white/25">    with open(</span><span className="text-green-300/80">"/sandbox/params.json"</span><span className="text-white/25">, encoding=</span><span className="text-yellow-300/80">"utf-8"</span><span className="text-white/25">) as f:</span>
<span className="text-white/25">        params = json.load(f)</span>
<span className="text-white/25">voice_name  = params.get(</span><span className="text-amber-300">"voice"</span><span className="text-white/25">,  </span><span className="text-amber-300">"default"</span><span className="text-white/25">)    </span><span className="text-white/20"># user picks a voice</span>
<span className="text-white/25">speech_rate = params.get(</span><span className="text-amber-300">"speed"</span><span className="text-white/25">,  </span><span className="text-purple-300">1.0</span><span className="text-white/25">)      </span><span className="text-white/20"># user sets speed</span>
<span className="text-white/25">denoiser_on = params.get(</span><span className="text-amber-300">"denoise"</span><span className="text-white/25">, </span><span className="text-purple-300">False</span><span className="text-white/25">)  </span><span className="text-white/20"># user toggles on/off</span>

<span className="text-white/25"># 3. Run inference with params applied</span>
<span className="text-white/25">output = your_model.generate(</span>
<span className="text-white/25">    text=text,</span>
<span className="text-white/25">    voice=voice_name,</span>
<span className="text-white/25">    speed=speech_rate,</span>
<span className="text-white/25">    denoise=denoiser_on</span>
<span className="text-white/25">)</span>

<span className="text-white/25"># 4. Write result to /sandbox/output/</span>
<span className="text-emerald-300/80">os.makedirs(</span><span className="text-green-300/80">"/sandbox/output"</span><span className="text-emerald-300/80">, exist_ok=</span><span className="text-purple-300">True</span><span className="text-emerald-300/80">)</span>
<span className="text-white/25">with open(</span><span className="text-green-300/80">"/sandbox/output/result.wav"</span><span className="text-white/25">, </span><span className="text-yellow-300/80">"wb"</span><span className="text-white/25">) as f:</span>
<span className="text-white/25">    f.write(output)</span>
<span className="text-white/25">print(</span><span className="text-yellow-300/80">f"Done. Output written to /sandbox/output/result.wav"</span><span className="text-white/25">)</span></pre>
                            <p className="text-white/30 text-[10px] mt-1">The contract is simple: read <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/input.txt</code> + <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/params.json</code>, write results to <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px]">/sandbox/output/</code>. Use any language — Python, Node.js, R, Go, Rust, etc.</p>
                          </div>

                          {/* Step 4: Build the image */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">4</span>
                              Build the Docker image
                            </p>
                            <div className="space-y-1">
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">cd mymodel</code>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">docker build -t mymodel:latest .</code>
                              </div>
                            </div>
                          </div>

                          {/* Step 5: Test locally with sandbox folders */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">5</span>
                              Test locally — simulate the sandbox
                            </p>
                            <div className="space-y-1.5">
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">mkdir -p test/sandbox/output</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Create the sandbox folder structure locally</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">echo "I love this product!" &gt; test/sandbox/input.txt</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Write a test input</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">echo {"'{\"voice\": \"female_1\", \"speed\": 1.2}'"} &gt; test/sandbox/params.json</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Write test params (simulates user picking a voice & speed)</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">docker run --rm -v ./test/sandbox:/sandbox mymodel:latest</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Mount local sandbox folder into container and run</p>
                                  <p className="text-amber-400/50 text-[9px] mt-0.5">Windows: use full path — <code className="text-amber-300/60 bg-amber-500/10 px-1 rounded">docker run --rm -v "%cd%/test/sandbox:/sandbox" mymodel:latest</code></p>
                                </div>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">ls test/sandbox/output/</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Check the output — any files here means your model works!</p>
                                </div>
                              </div>
                            </div>
                          </div>

                          {/* Step 6: Export as .tar */}
                          <div>
                            <p className="text-white/70 text-xs font-semibold mb-1.5">
                              <span className="w-5 h-5 rounded-full bg-cyan-500/20 text-cyan-300 text-xs inline-flex items-center justify-center font-bold mr-1.5">6</span>
                              Export your image as .tar
                            </p>
                            <div className="space-y-1">
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">docker save mymodel:latest -o mymodel.tar</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Creates a .tar file with your complete image (weights included)</p>
                                </div>
                              </div>
                              <div className="flex items-start gap-3">
                                <span className="text-emerald-400 font-mono text-xs flex-shrink-0 mt-0.5">$</span>
                                <div>
                                  <code className="text-emerald-300/80 bg-black/30 px-2 py-0.5 rounded text-xs font-mono">ls -lh mymodel.tar</code>
                                  <p className="text-white/25 text-[10px] mt-0.5">Verify the file size — can be several GB, that's normal</p>
                                </div>
                              </div>
                            </div>
                          </div>
                        </div>

                        {/* Quick reference box */}
                        <div className="mt-4 p-3 rounded-lg bg-cyan-500/10 border border-cyan-500/20">
                          <p className="text-cyan-300 text-[10px] uppercase tracking-wider font-semibold mb-1.5">Quick Reference — All Commands</p>
                          <pre className="text-[10px] leading-relaxed font-mono overflow-x-auto">
<span className="text-white/25"># 1. Create sandbox folder + test params</span>
<span className="text-emerald-300/80">mkdir -p test/sandbox/output</span>
<span className="text-emerald-300/80">echo "your test input here" &gt; test/sandbox/input.txt</span>
<span className="text-emerald-300/80">echo '{}' &gt; test/sandbox/params.json</span>

<span className="text-white/25"># 2. Build and test (use CPU torch to keep image small)</span>
<span className="text-emerald-300/80">docker build -t mymodel:latest .</span>
<span className="text-emerald-300/80">docker run --rm -v ./test/sandbox:/sandbox mymodel:latest</span>
<span className="text-white/25"># Windows:    -v "%cd%/test/sandbox:/sandbox"</span>
<span className="text-emerald-300/80">ls test/sandbox/output/</span>

<span className="text-white/25"># 3. Export for upload</span>
<span className="text-emerald-300/80">docker save mymodel:latest -o mymodel.tar</span></pre>
                        </div>
                      </div>

                      {/* I/O Protocol */}
                      <div>
                        <h4 className="text-white font-semibold mb-2">The Sandbox I/O Protocol</h4>
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-3">
                          <div className="p-3 rounded-lg bg-cyan-500/10 border border-cyan-500/20">
                            <p className="text-cyan-300 text-xs font-semibold uppercase tracking-wider mb-1">Input</p>
                            <code className="text-white/70 text-xs font-mono">/sandbox/input.txt</code>
                            <p className="text-white/40 text-xs mt-1">Plain text — the user's prompt</p>
                          </div>
                          <div className="p-3 rounded-lg bg-violet-500/10 border border-violet-500/20">
                            <p className="text-violet-300 text-xs font-semibold uppercase tracking-wider mb-1">Params</p>
                            <code className="text-white/70 text-xs font-mono">/sandbox/params.json</code>
                            <p className="text-white/40 text-xs mt-1">JSON — user-chosen settings</p>
                          </div>
                          <div className="p-3 rounded-lg bg-emerald-500/10 border border-emerald-500/20">
                            <p className="text-emerald-300 text-xs font-semibold uppercase tracking-wider mb-1">Output</p>
                            <code className="text-white/70 text-xs font-mono">/sandbox/output/</code>
                            <p className="text-white/40 text-xs mt-1">Write result files here</p>
                          </div>
                        </div>
                      </div>

                      {/* Output formats */}
                      <div>
                        <h4 className="text-white font-semibold mb-2">Supported Output Formats (auto-detected by extension)</h4>
                        <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                          {[
                            { type: "Text",  ext: ".txt .json .md",   color: "text-blue-300" },
                            { type: "Image", ext: ".png .jpg .webp",   color: "text-green-300" },
                            { type: "Audio", ext: ".wav .mp3 .ogg",    color: "text-pink-300" },
                            { type: "Data",  ext: ".csv .pdf",   color: "text-emerald-300" },
                          ].map((r) => (
                            <div key={r.type} className="p-2 rounded-lg bg-black/25 border border-white/10">
                              <p className={`text-xs font-semibold ${r.color}`}>{r.type}</p>
                              <code className="text-white/40 text-[11px] font-mono">{r.ext}</code>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Key rules */}
                      <div>
                        <h4 className="text-white font-semibold mb-2">Mandatory Rules</h4>
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-1.5">
                          {[
                            ["✅", "Read /sandbox/input.txt for user input"],
                            ["✅", "Read /sandbox/params.json for settings"],
                            ["✅", "Write ALL output files to /sandbox/output/"],
                            ["✅", "Container must exit on its own (no server loop)"],
                            ["❌", "No internet access (--network=none)"],
                            ["❌", "No stdin — don't read from terminal"],
                            ["❌", "Pre-download weights/assets during BUILD, not runtime"],
                            ["❌", "Max 4 GB RAM, 1 CPU core"],
                          ].map(([icon, rule]) => (
                            <div key={rule} className="flex items-start gap-2 text-xs py-0.5">
                              <span className="flex-shrink-0">{icon}</span>
                              <span className="text-white/60">{rule}</span>
                            </div>
                          ))}
                        </div>
                      </div>

                      {/* Params reading — multi-language + scenario */}
                      <div>
                        <h4 className="text-white font-semibold mb-2">How to Read & Use <code className="text-violet-300 font-mono text-xs bg-violet-500/10 px-1.5 py-0.5 rounded">/sandbox/params.json</code></h4>

                        <p className="text-white/40 text-xs mb-3 leading-relaxed">
                          When your model has parameters (defined in the upload form above), the platform writes them as JSON to <code className="text-green-300/80 bg-black/30 px-1 rounded text-[10px] font-mono">/sandbox/params.json</code>. Your code <strong className="text-white/60">must read this file</strong> and apply the values to control model behavior at runtime.
                        </p>

                        {/* TTS Scenario */}
                        <div className="p-3 rounded-lg bg-amber-500/8 border border-amber-500/15 mb-4">
                          <p className="text-amber-300 text-xs font-semibold mb-1.5">📖 Scenario: TTS Model with 5 Voices</p>
                          <p className="text-white/50 text-[11px] leading-relaxed">
                            Imagine a Text-to-Speech model that supports 5 different voices: <code className="text-amber-300/80 bg-amber-500/10 px-1 rounded text-[10px]">male_1, male_2, female_1, female_2, child</code>. 
                            You define a <strong className="text-white/65">"voice"</strong> parameter (type <em>select</em>) with these 5 options. 
                            When a user runs the model, they pick a voice — the platform writes <code className="text-amber-300/80 bg-amber-500/10 px-1 rounded text-[10px]">{'{'} "voice": "female_1" {'}'}</code> 
                            to params.json. Your code reads this and loads the correct voice model for inference. 
                            Without parameters, you'd need 5 separate models — parameters make one model flexible.
                          </p>
                        </div>

                        {/* Code examples */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 mb-3">
                          <div className="p-3 rounded-lg bg-black/30 border border-white/8 font-mono text-[11px] leading-relaxed">
                            <p className="text-cyan-300/80 text-[10px] uppercase tracking-wider font-semibold mb-1.5">Python</p>
                            <p className="text-white/55">import json, os</p>
                            <p className="text-white/55">params = {"{}"}</p>
                            <p className="text-white/55">if os.path.exists(<span className="text-green-300">"/sandbox/params.json"</span>):</p>
                            <p className="text-white/55">  with open(<span className="text-green-300">"/sandbox/params.json"</span>) as f:</p>
                            <p className="text-white/55">    params = json.load(f)</p>
                            <p className="text-white/40 text-[10px] mt-1">voice = params.get(<span className="text-amber-300">"voice"</span>, <span className="text-amber-300">"default"</span>)</p>
                            <p className="text-white/40 text-[10px]">speed = float(params.get(<span className="text-amber-300">"speed"</span>, <span className="text-purple-300">1.0</span>))</p>
                          </div>
                          <div className="p-3 rounded-lg bg-black/30 border border-white/8 font-mono text-[11px] leading-relaxed">
                            <p className="text-cyan-300/80 text-[10px] uppercase tracking-wider font-semibold mb-1.5">Node.js</p>
                            <p className="text-white/55">const fs = require('fs');</p>
                            <p className="text-white/55">let params = {"{}"};</p>
                            <p className="text-white/55">if (fs.existsSync(<span className="text-green-300">"/sandbox/params.json"</span>))</p>
                            <p className="text-white/55">  params = JSON.parse(</p>
                            <p className="text-white/55">    fs.readFileSync(<span className="text-green-300">"/sandbox/params.json"</span>)</p>
                            <p className="text-white/55">  );</p>
                            <p className="text-white/40 text-[10px] mt-1">const voice = params.voice || <span className="text-amber-300">"default"</span>;</p>
                          </div>
                          <div className="p-3 rounded-lg bg-black/30 border border-white/8 font-mono text-[11px] leading-relaxed">
                            <p className="text-cyan-300/80 text-[10px] uppercase tracking-wider font-semibold mb-1.5">Go</p>
                            <p className="text-white/55">import "encoding/json"</p>
                            <p className="text-white/55">import "os"</p>
                            <p className="text-white/55">params := map[string]interface{"{}"}{"{}"}</p>
                            <p className="text-white/55">data, err := os.ReadFile(</p>
                            <p className="text-white/55">  <span className="text-green-300">"/sandbox/params.json"</span>)</p>
                            <p className="text-white/55">json.Unmarshal(data, &params)</p>
                            <p className="text-white/40 text-[10px] mt-1">voice := params[<span className="text-amber-300">"voice"</span>]</p>
                          </div>
                          <div className="p-3 rounded-lg bg-black/30 border border-white/8 font-mono text-[11px] leading-relaxed">
                            <p className="text-cyan-300/80 text-[10px] uppercase tracking-wider font-semibold mb-1.5">Bash / Any Binary</p>
                            <p className="text-white/55"># Use jq to extract values</p>
                            <p className="text-white/55">voice=$(jq -r '.voice' \</p>
                            <p className="text-white/55">  <span className="text-green-300">/sandbox/params.json</span>)</p>
                            <p className="text-white/55"># Fallback if jq not available</p>
                            <p className="text-white/55">voice=$({"{"}cat <span className="text-green-300">/sandbox/params.json</span> | \</p>
                            <p className="text-white/55">  python3 -c "import json,sys;\</p>
                            <p className="text-white/55">  print(json.load(sys.stdin).get('<span className="text-amber-300">voice</span>','default'))"{"}"})</p>
                          </div>
                        </div>

                        <p className="text-white/30 text-[10px] leading-relaxed">
                          <strong className="text-white/45">Key point:</strong> Always provide a sensible default value. If params.json is empty or missing, your model should still run correctly with fallback settings.
                        </p>
                      </div>

                      <div className="p-3 rounded-lg bg-cyan-500/10 border border-cyan-500/20 text-xs text-white/50">
                        Max upload size: <strong className="text-white/70">20 GB</strong> · Your .tar file holds the complete Docker image with all weights baked in.
                      </div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              {/* Guide 2 content: AI Prompt */}
              <AnimatePresence>
                {showAIPrompt && (
                  <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} exit={{ opacity: 0, height: 0 }} className="overflow-hidden">
                    <div className="rounded-xl border border-violet-500/20 bg-violet-500/5 p-6 mb-6 space-y-4">
                      <div>
                        <h4 className="text-violet-300 font-semibold flex items-center gap-2">
                          <Bot className="w-4 h-4" /> AI System Prompt
                        </h4>
                        <p className="text-white/40 text-xs mt-1">
                          Paste this prompt into ChatGPT, Claude, or GitHub Copilot. It generates a complete <strong className="text-white/70">Dockerfile + inference script + dependency setup</strong> in any language based on your form values above. Fill in your model info first for a better result.
                        </p>
                      </div>

                      <div className="relative">
                        <pre className="rounded-lg border border-violet-500/20 bg-black/40 p-4 text-[11px] leading-relaxed text-white/55 font-mono max-h-56 overflow-auto whitespace-pre-wrap">{dockerSystemPrompt.slice(0, 4000)}{dockerSystemPrompt.length > 4000 ? "..." : ""}</pre>
                        <button
                          type="button"
                          onClick={() => {
                            navigator.clipboard.writeText(dockerSystemPrompt);
                            setCopiedPrompt(true);
                            setTimeout(() => setCopiedPrompt(false), 2500);
                          }}
                          className={cn(
                            "absolute top-3 right-3 flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium transition-all",
                            copiedPrompt
                              ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                              : "bg-violet-500/20 text-violet-300 border border-violet-500/30 hover:bg-violet-500/30"
                          )}
                        >
                          {copiedPrompt ? <><ClipboardCheck className="w-3.5 h-3.5" /> Copied!</> : <><Copy className="w-3.5 h-3.5" /> Copy Prompt</>}
                        </button>
                      </div>

                      <p className="text-white/30 text-xs">
                        💡 The prompt uses your current form values. Fill in model name, category, tech stack, and I/O types above for the best auto-generated result.
                      </p>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

              <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-5">
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Model Name *</label>
                  <input value={form.name} onChange={(e) => set("name", e.target.value)} required className="input" placeholder="My Awesome Model" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Category *</label>
                  <select value={form.category} onChange={(e) => set("category", e.target.value)} className="input">
                    {CATEGORIES.map((c) => (
                      <option key={c} value={c} className="bg-[#0f0f1a]">{c.toUpperCase()}</option>
                    ))}
                  </select>
                </div>
                <div className="md:col-span-2">
                  <label className="block text-sm text-white/50 mb-1.5">Short Description *</label>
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
                  <input value={form.tech_stack} onChange={(e) => set("tech_stack", e.target.value)} className="input" placeholder="PyTorch, Transformers, CUDA" />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Example Input</label>
                  <textarea value={form.example_input} onChange={(e) => set("example_input", e.target.value)} rows={2} className="input resize-none font-mono text-sm" placeholder="Sample input..." />
                </div>
                <div>
                  <label className="block text-sm text-white/50 mb-1.5">Example Output</label>
                  <textarea value={form.example_output} onChange={(e) => set("example_output", e.target.value)} rows={2} className="input resize-none font-mono text-sm" placeholder="Expected output..." />
                </div>

                {/* Input / Output Types */}
                <div className="md:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-5">
                  <div>
                    <label className="block text-sm text-white/50 mb-2">Input Types</label>
                    <div className="flex flex-wrap gap-2">
                      {IO_TYPES.map((t) => {
                        const active = form.input_types.includes(t.value);
                        return (
                          <button type="button" key={t.value} onClick={() => toggleType("input_types", t.value)}
                            className={cn("flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border transition-all", active ? "border-brand-500/60 bg-brand-500/15 text-brand-300" : "border-white/10 bg-white/3 text-white/40 hover:border-white/20 hover:text-white/60")}>
                            {t.icon} {t.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm text-white/50 mb-2">Output Types</label>
                    <div className="flex flex-wrap gap-2">
                      {IO_TYPES.map((t) => {
                        const active = form.output_types.includes(t.value);
                        return (
                          <button type="button" key={t.value} onClick={() => toggleType("output_types", t.value)}
                            className={cn("flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium border transition-all", active ? "border-purple-500/60 bg-purple-500/15 text-purple-300" : "border-white/10 bg-white/3 text-white/40 hover:border-white/20 hover:text-white/60")}>
                            {t.icon} {t.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                </div>

                {/* ─── CSV Template Upload (only shown when csv input type selected) ─── */}
                {form.input_types.includes("csv") && (
                  <div className="md:col-span-2">
                    <label className="block text-sm text-white/50 mb-1.5">
                      Example CSV Template <span className="text-white/30">(column headers only — data rows will be stripped)</span>
                    </label>
                    <p className="text-white/30 text-[11px] mb-2">
                      Upload a sample CSV to define the expected input columns. Only the header row is saved — users can download this template to fill in their own data.
                    </p>
                    <div className="flex items-center gap-3">
                      <label className={cn(
                        "cursor-pointer flex items-center gap-2 px-4 py-2.5 rounded-lg border text-sm font-medium transition-all",
                        csvTemplateFile
                          ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-300"
                          : "border-white/10 bg-white/3 text-white/40 hover:border-white/20 hover:text-white/60"
                      )}>
                        <Upload className="w-4 h-4" />
                        {csvTemplateFile ? csvTemplateFile.name : "Upload CSV"}
                        <input type="file" accept=".csv" onChange={handleCsvTemplateChange} className="hidden" />
                      </label>
                      {csvTemplateFile && (
                        <button type="button" onClick={() => { setCsvTemplateFile(null); setCsvColumns([]); }}
                          className="text-red-400/60 hover:text-red-400 text-xs px-2 py-1 rounded hover:bg-red-500/10 transition-all">
                          Remove
                        </button>
                      )}
                    </div>
                    {csvColumns.length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        <span className="text-white/30 text-[10px] self-center mr-1">Detected columns:</span>
                        {csvColumns.map((col, i) => (
                          <span key={i} className="px-2 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300 text-[10px] font-mono">
                            {col}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* ─── Model Parameters ─── */}
                <div className="md:col-span-2">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <label className="text-white/60 text-xs uppercase tracking-wider font-medium block mb-0.5">Model Parameters <span className="text-white/30 normal-case">(optional)</span></label>
                      <p className="text-white/30 text-[11px]">Your container reads these from <code className="font-mono bg-white/5 px-1 rounded text-white/50">/sandbox/params.json</code></p>
                    </div>
                    <button type="button" onClick={addParam} className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/30 text-violet-300 text-xs font-medium hover:bg-violet-500/25 transition-all flex-shrink-0 ml-4">
                      <Plus className="w-3.5 h-3.5" /> Add Parameter
                    </button>
                  </div>
                  {modelParams.length === 0 ? (
                    <div className="rounded-xl border border-dashed border-white/10 bg-white/2 py-8 text-center">
                      <Settings2 className="w-8 h-8 text-white/15 mx-auto mb-2" />
                      <p className="text-white/25 text-sm">No parameters — model runs with fixed settings</p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {modelParams.map((param, pi) => (
                        <div key={pi} className="rounded-xl border border-white/10 bg-white/3 p-4 space-y-3">
                          <div className="flex items-center justify-between mb-1">
                            <span className="text-white/50 text-xs font-mono">Parameter #{pi + 1}</span>
                            <button type="button" onClick={() => removeParam(pi)} className="text-red-400/60 hover:text-red-400 transition-colors p-1 rounded hover:bg-red-500/10"><Trash2 className="w-3.5 h-3.5" /></button>
                          </div>
                          <div className="grid grid-cols-3 gap-3">
                            <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Internal Name *</label><input type="text" placeholder="e.g. speaker" value={param.name} onChange={(e) => updateParam(pi, "name", e.target.value)} className="input text-sm w-full" /></div>
                            <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Display Label *</label><input type="text" placeholder="e.g. Voice" value={param.label} onChange={(e) => updateParam(pi, "label", e.target.value)} className="input text-sm w-full" /></div>
                            <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Type</label><select value={param.type} onChange={(e) => updateParam(pi, "type", e.target.value as ModelParam["type"])} className="input text-sm w-full"><option value="select">Dropdown</option><option value="text">Text</option><option value="number">Number</option><option value="boolean">Toggle</option></select></div>
                          </div>
                          <div className="grid grid-cols-2 gap-3">
                            <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Description</label><input type="text" placeholder="Explain what this does" value={param.description ?? ""} onChange={(e) => updateParam(pi, "description", e.target.value)} className="input text-sm w-full" /></div>
                            <div>
                              <label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Default Value</label>
                              {param.type === "boolean" ? <select value={String(param.default ?? false)} onChange={(e) => updateParam(pi, "default", e.target.value === "true")} className="input text-sm w-full"><option value="false">Off</option><option value="true">On</option></select>
                              : param.type === "number" ? <input type="number" placeholder="e.g. 1" value={String(param.default ?? "")} onChange={(e) => updateParam(pi, "default", Number(e.target.value))} className="input text-sm w-full" />
                              : <input type="text" placeholder={param.type === "select" ? "e.g. default" : "default text"} value={String(param.default ?? "")} onChange={(e) => updateParam(pi, "default", e.target.value)} className="input text-sm w-full" />}
                            </div>
                          </div>
                          {param.type === "number" && (
                            <div className="grid grid-cols-3 gap-3">
                              <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Min</label><input type="number" placeholder="0" value={param.min ?? ""} onChange={(e) => updateParam(pi, "min", Number(e.target.value))} className="input text-sm w-full" /></div>
                              <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Max</label><input type="number" placeholder="100" value={param.max ?? ""} onChange={(e) => updateParam(pi, "max", Number(e.target.value))} className="input text-sm w-full" /></div>
                              <div><label className="text-white/40 text-[10px] uppercase tracking-wider mb-1 block">Step</label><input type="number" placeholder="1" value={param.step ?? ""} onChange={(e) => updateParam(pi, "step", Number(e.target.value))} className="input text-sm w-full" /></div>
                            </div>
                          )}
                          {param.type === "select" && (
                            <div>
                              <div className="flex items-center justify-between mb-2">
                                <label className="text-white/40 text-[10px] uppercase tracking-wider">Dropdown Options</label>
                                <button type="button" onClick={() => addOption(pi)} className="flex items-center gap-1 text-[11px] text-violet-400/70 hover:text-violet-300"><Plus className="w-3 h-3" /> Add Option</button>
                              </div>
                              <div className="flex gap-2 mb-3">
                                <input type="text" placeholder="Quick add: Jon, Lea, Gary..." id={`quick-add-${pi}`} className="input text-xs flex-1"
                                  onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); const items = (e.currentTarget.value).split(",").map(s => s.trim()).filter(Boolean); setModelParams(p => p.map((param, idx) => idx !== pi ? param : {...param, options: [...(param.options ?? []), ...items.map(item => ({value: item.toLowerCase().replace(/\s+/g, "_"), label: item}))]})); e.currentTarget.value = ""; }}} />
                                <button type="button" onClick={() => { const input = document.getElementById(`quick-add-${pi}`) as HTMLInputElement; if (!input) return; const items = input.value.split(",").map(s => s.trim()).filter(Boolean); if (!items.length) return; setModelParams(p => p.map((param, idx) => idx !== pi ? param : {...param, options: [...(param.options ?? []), ...items.map(item => ({value: item.toLowerCase().replace(/\s+/g, "_"), label: item}))]})); input.value = ""; }} className="flex items-center gap-1 px-3 py-1.5 rounded-lg bg-violet-500/15 border border-violet-500/30 text-violet-300 text-xs font-medium hover:bg-violet-500/25 transition-all flex-shrink-0"><Plus className="w-3 h-3" /> Add All</button>
                              </div>
                              {(param.options ?? []).length === 0 ? <p className="text-white/20 text-xs italic">No options — type a list above or click Add Option</p> : (
                                <div className="space-y-2">{(param.options ?? []).map((opt, oi) => (
                                  <div key={oi} className="flex items-center gap-2">
                                    <input type="text" placeholder="value (e.g. male_1)" value={opt.value} onChange={(e) => updateOption(pi, oi, "value", e.target.value)} className="input text-xs flex-1 font-mono" />
                                    <input type="text" placeholder="label (e.g. Male Voice 1)" value={opt.label} onChange={(e) => updateOption(pi, oi, "label", e.target.value)} className="input text-xs flex-1" />
                                    <button type="button" onClick={() => removeOption(pi, oi)} className="text-red-400/50 hover:text-red-400 p-1.5 rounded hover:bg-red-500/10 flex-shrink-0"><Trash2 className="w-3 h-3" /></button>
                                  </div>
                                ))}</div>
                              )}
                            </div>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>

                {/* ─── Docker Image Upload ─── */}
                <div className="md:col-span-2">
                  <label className="block text-sm text-white/50 mb-1.5">
                    Docker Image <span className="text-white/30">(.tar file with all model weights) *</span>
                  </label>
                  <div onClick={() => fileInputRef.current?.click()}
                    className={cn("relative cursor-pointer border-2 border-dashed rounded-xl p-6 text-center transition-all", selectedFile ? "border-brand-500/40 bg-brand-500/5" : "border-white/10 hover:border-white/20 bg-white/2 hover:bg-white/3")}>
                    <input ref={fileInputRef} type="file" accept=".tar,application/x-tar" onChange={handleFileChange} className="hidden" />
                    {selectedFile ? (
                      <div className="space-y-3">
                        <div className="flex items-center gap-3">
                          <div className="w-11 h-11 rounded-xl bg-brand-500/20 flex items-center justify-center flex-shrink-0"><FileText className="w-5 h-5 text-brand-400" /></div>
                          <div className="flex-1 min-w-0 text-left">
                            <p className="text-white font-medium text-sm truncate">{selectedFile.name}</p>
                            <div className="flex flex-wrap items-center gap-2 mt-0.5">
                              <span className="text-xs px-2 py-0.5 rounded-full bg-white/5 border border-white/10 text-white/50">{formatBytes(selectedFile.size)}</span>
                              <span className="text-xs px-2 py-0.5 rounded-full bg-brand-500/10 border border-brand-500/20 text-brand-300/70">.tar</span>
                              {!submitting && <span className="text-white/30 text-xs hover:text-brand-400 cursor-pointer">Click to change</span>}
                            </div>
                          </div>
                        </div>
                        {submitting && (
                          <div className="space-y-1.5 pt-1">
                            <div className="flex items-center justify-between text-xs">
                              <span className="text-white/50 flex items-center gap-1.5">{uploadProgress < 100 ? <><Loader2 className="w-3 h-3 animate-spin text-brand-400" />Uploading...</> : <><CheckCircle2 className="w-3 h-3 text-emerald-400" />Testing on server...</>}</span>
                              <span className="font-mono font-semibold text-brand-300">{uploadProgress}%</span>
                            </div>
                            <div className="h-2 rounded-full bg-white/5 overflow-hidden"><motion.div className="h-full rounded-full bg-gradient-to-r from-brand-500 to-purple-500" initial={{ width: 0 }} animate={{ width: `${uploadProgress}%` }} transition={{ ease: "linear", duration: 0.25 }} /></div>
                            <div className="flex items-center justify-between text-[11px] text-white/30"><span className="font-mono">{formatBytes(uploadedBytes)} / {formatBytes(selectedFile.size)}</span>{uploadSpeed > 0 && uploadProgress < 100 && <span className="font-mono text-blue-300/60">{formatBytes(uploadSpeed)}/s</span>}</div>
                          </div>
                        )}
                      </div>
                    ) : (
                      <><Upload className="w-8 h-8 text-white/20 mx-auto mb-2" /><p className="text-white/50 text-sm">Click to select your Docker image (.tar)</p><p className="text-white/30 text-xs mt-1">Max 20 GB · Image with all model weights baked in</p></>
                    )}
                  </div>
                </div>

                <div className="md:col-span-2 flex gap-3 justify-end">
                  <button type="button" onClick={() => { setShowForm(false); setSelectedFile(null); setCsvTemplateFile(null); setCsvColumns([]); }} className="btn-secondary py-2 px-5">Cancel</button>
                  <button type="submit" disabled={submitting} className="btn-primary">{submitting ? <><Loader2 className="w-4 h-4 animate-spin" />Uploading...</> : <><Upload className="w-4 h-4" />Submit for Testing</>}</button>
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
          <div className="space-y-6">
            {/* ─── Edit Form Modal ─── */}
            {editingModelId && editForm && (
              <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="glass-card p-6 mb-4 border border-brand-500/30">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-white font-semibold flex items-center gap-2">
                    <Edit className="w-5 h-5 text-brand-400" />
                    Edit Model
                  </h3>
                  <button onClick={handleCancelEdit} className="p-1.5 rounded-lg hover:bg-white/5 text-white/40 hover:text-white">
                    <X className="w-5 h-5" />
                  </button>
                </div>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-4">
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Name</label>
                    <input value={editForm.name} onChange={(e) => setEditForm({...editForm, name: e.target.value})}
                      className="input text-sm" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Category</label>
                    <select value={editForm.category} onChange={(e) => setEditForm({...editForm, category: e.target.value as ModelCategory})}
                      className="input text-sm">
                      {CATEGORIES.map((c) => (<option key={c} value={c}>{c}</option>))}
                    </select>
                  </div>
                  <div className="md:col-span-2">
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Short Description</label>
                    <input value={editForm.short_description} onChange={(e) => setEditForm({...editForm, short_description: e.target.value})}
                      className="input text-sm" />
                  </div>
                  <div className="md:col-span-2">
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Full Description</label>
                    <textarea value={editForm.description} onChange={(e) => setEditForm({...editForm, description: e.target.value})}
                      className="input text-sm resize-none" rows={3} />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Price ($)</label>
                    <input type="number" min={0} step={0.01} value={editForm.price} onChange={(e) => setEditForm({...editForm, price: parseFloat(e.target.value) || 0})}
                      className="input text-sm" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Version</label>
                    <input value={editForm.version} onChange={(e) => setEditForm({...editForm, version: e.target.value})}
                      className="input text-sm" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">License Type</label>
                    <input value={editForm.license_type} onChange={(e) => setEditForm({...editForm, license_type: e.target.value})}
                      className="input text-sm" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Free Trial Limit</label>
                    <input type="number" min={0} value={editForm.free_trial_limit} onChange={(e) => setEditForm({...editForm, free_trial_limit: parseInt(e.target.value) || 0})}
                      className="input text-sm" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Tags (comma-separated)</label>
                    <input value={editForm.tags} onChange={(e) => setEditForm({...editForm, tags: e.target.value})}
                      className="input text-sm" placeholder="nlp, transformer, gpt" />
                  </div>
                  <div>
                    <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Tech Stack (comma-separated)</label>
                    <input value={editForm.tech_stack} onChange={(e) => setEditForm({...editForm, tech_stack: e.target.value})}
                      className="input text-sm" placeholder="Python, PyTorch" />
                  </div>
                  {/* ─── Sale Settings ─── */}
                  <div className="md:col-span-2 border-t border-white/10 pt-4 mt-2">
                    <h4 className="text-white font-medium flex items-center gap-2 mb-3">
                      <Tag className="w-4 h-4 text-amber-400" /> Sale Settings
                    </h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Sale Price ($) <span className="text-amber-400/60">— leave empty for no sale</span></label>
                        <input type="number" min={0} step={0.01} value={editForm.sale_price ?? ""}
                          onChange={(e) => setEditForm({...editForm, sale_price: e.target.value ? parseFloat(e.target.value) : null})}
                          className="input text-sm" placeholder="29.99" />
                      </div>
                      <div>
                        <label className="text-white/40 text-xs uppercase tracking-wider block mb-1">Sale End Date <span className="text-amber-400/60">— when the sale expires</span></label>
                        <input type="datetime-local" value={editForm.sale_end ? editForm.sale_end.slice(0, 16) : ""}
                          onChange={(e) => setEditForm({...editForm, sale_end: e.target.value ? new Date(e.target.value).toISOString() : ""})}
                          className="input text-sm" />
                      </div>
                    </div>
                  </div>
                </div>
                <div className="flex justify-end gap-3">
                  <button onClick={handleCancelEdit} className="btn-secondary py-2 px-5">Cancel</button>
                  <button onClick={handleSaveEdit} disabled={saving} className="btn-primary py-2 px-5">
                    {saving ? <><Loader2 className="w-4 h-4 animate-spin" /> Saving...</> : <><Save className="w-4 h-4" /> Save Changes</>}
                  </button>
                </div>
              </motion.div>
            )}

            {/* ─── Models List ─── */}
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
                    <div key={m.id} className={cn("p-4 rounded-xl bg-white/3 border transition-all", editingModelId === m.id ? "border-brand-500/30 bg-brand-500/5" : "border-white/5 hover:border-white/10")}>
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
                            {m.sale_price && m.sale_price > 0 && (
                              <span className="text-xs px-1.5 py-0.5 rounded-full bg-amber-500/10 border border-amber-500/20 text-amber-400">
                                Sale ${m.sale_price.toFixed(2)}
                              </span>
                            )}
                          </div>
                          <p className="text-white/40 text-sm truncate">{m.short_description}</p>
                        </div>
                        <div className="text-right text-sm flex-shrink-0">
                          <p className="text-white font-medium">{formatPrice(m.price)}</p>
                          <p className="text-white/30 text-xs">{formatNumber(m.total_downloads)} DL</p>
                        </div>
                        <div className="flex items-center gap-1 flex-shrink-0">
                          <button onClick={() => window.open(`/marketplace/${m.slug}`, "_blank")}
                            className="p-2 rounded-lg hover:bg-white/5 text-white/30 hover:text-white transition-all" title="View">
                            <ChevronRight className="w-4 h-4" />
                          </button>
                          <button onClick={() => handleEditModel(m)}
                            className="p-2 rounded-lg hover:bg-brand-500/10 text-white/30 hover:text-brand-400 transition-all" title="Edit">
                            <Edit className="w-4 h-4" />
                          </button>
                          <button onClick={() => handleDeleteModel(m.id, m.name)}
                            className="p-2 rounded-lg hover:bg-red-500/10 text-white/30 hover:text-red-400 transition-all" title="Delete">
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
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
