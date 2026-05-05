"use client";

import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Library, Bot, Play, ArrowRight, Star, Download,
  Clock, ExternalLink, BookOpen, RefreshCw, X, ArrowLeft, Zap
} from "lucide-react";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { formatNumber, getCategoryColor, getCategoryIcon, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";
import SandboxRunner from "@/components/SandboxRunner";
import { AIModel } from "@/types";

interface LibraryModel {
  id: string;
  name: string;
  slug: string;
  short_description: string;
  description?: string;
  category: string;
  version: string;
  price: number;
  docker_image_tag?: string;
  input_types: string[];
  output_types: string[];
  model_params: any[];
  example_input?: string;
  example_output?: string;
  free_trial_limit: number;
  license_type: string;
  average_rating: number;
  total_downloads: number;
  developer_name: string;
  purchased_at: string;
  is_free: boolean;
  purchase_type: string;
  rental_expires_at: string | null;
  rental_active: boolean;
}

function rentalInfo(item: LibraryModel): { label: string; color: string; expired: boolean } {
  if (item.purchase_type !== "rent") return { label: "Owned", color: "badge-green", expired: false };
  if (!item.rental_active || !item.rental_expires_at) return { label: "Expired", color: "badge-red", expired: true };
  const remaining = new Date(item.rental_expires_at).getTime() - Date.now();
  const days = Math.floor(remaining / 86400000);
  const hours = Math.floor((remaining % 86400000) / 3600000);
  if (days > 0) return { label: `${days}d ${hours}h left`, color: "badge-amber", expired: false };
  if (hours > 0) return { label: `${hours}h left`, color: "badge-amber", expired: false };
  return { label: "Expiring soon", color: "badge-amber", expired: false };
}

function libraryToAIModel(m: LibraryModel): AIModel {
  return {
    id: m.id,
    name: m.name,
    slug: m.slug,
    short_description: m.short_description,
    description: m.description || "",
    category: m.category as AIModel["category"],
    price: m.price,
    version: m.version,
    docker_image_tag: m.docker_image_tag || "",
    input_types: m.input_types || [],
    output_types: m.output_types || [],
    model_params: (m.model_params || []) as AIModel["model_params"],
    example_input: m.example_input,
    example_output: m.example_output,
    free_trial_limit: m.free_trial_limit,
    license_type: m.license_type,
    average_rating: m.average_rating,
    total_downloads: m.total_downloads,
    thumbnail_url: "",
    tags: [],
    status: "approved" as AIModel["status"],
    is_featured: false,
    total_revenue: 0,
    rating_count: 0,
    rental_options: [],
    sale_price: null,
    sale_end: null,
    csv_template_path: "",
    developer: { id: "", username: m.developer_name },
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    tech_stack: [],
  };
}

export default function LibraryPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const [models, setModels] = useState<LibraryModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeSandbox, setActiveSandbox] = useState<LibraryModel | null>(null);

  useEffect(() => {
    loadFromStorage();
    if (!useAuthStore.getState().user) {
      router.push("/auth/login");
      return;
    }
    loadLibrary();
  }, []);

  const loadLibrary = async () => {
    try {
      const { data } = await api.get("/payments/library");
      setModels(data);
    } catch {
      toast("Failed to load library", "error");
    } finally {
      setLoading(false);
    }
  };

  const handleRemoveRental = async (modelId: string, modelName: string) => {
    if (!confirm(`Remove "${modelName}" from your library?`)) return;
    try {
      await api.post(`/payments/remove-rental/${modelId}`);
      setModels((prev) => prev.filter((m) => m.id !== modelId));
      toast("Removed from library", "info");
    } catch {
      toast("Failed to remove", "error");
    }
  };

  const owned = models.filter((m) => m.purchase_type === "buy");
  const rented = models.filter((m) => m.purchase_type === "rent" && m.rental_active);
  const expired = models.filter((m) => m.purchase_type === "rent" && !m.rental_active);

  if (!user) return null;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        {activeSandbox ? (
          <>
            {/* Sandbox Header */}
            <div className="mb-6">
              <button
                onClick={() => setActiveSandbox(null)}
                className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full glass border border-white/10 text-white/60 hover:text-white hover:border-white/20 text-xs font-medium transition-all mb-4"
              >
                <ArrowLeft className="w-3 h-3" />
                Back to Library
              </button>
              <h1 className="text-3xl font-bold text-white">Use Model</h1>
            </div>
            <SandboxRunner
              model={libraryToAIModel(activeSandbox)}
              onClose={() => setActiveSandbox(null)}
            />
          </>
        ) : (
          <>
            <div className="mb-8">
              <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full glass border border-emerald-500/30 text-emerald-300 text-xs font-medium mb-4">
                <BookOpen className="w-3 h-3" />
                My Library
              </div>
              <h1 className="text-4xl font-bold text-white mb-2">My Library</h1>
              <p className="text-white/50">
                {models.length > 0
                  ? `${owned.length} owned · ${rented.length} renting · ${expired.length} expired`
                  : "Your models will appear here."}
              </p>
            </div>

            {loading ? (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {[1, 2, 3].map((i) => (
                  <div key={i} className="h-48 bg-white/3 rounded-2xl animate-pulse" />
                ))}
              </div>
            ) : models.length === 0 ? (
              <div className="text-center py-20">
                <Library className="w-20 h-20 text-white/5 mx-auto mb-6" />
                <h2 className="text-2xl font-semibold text-white mb-2">Your library is empty</h2>
                <p className="text-white/40 mb-8 max-w-md mx-auto">
                  Buy or rent AI models from the marketplace and they'll appear here.
                </p>
                <Link href="/marketplace" className="btn-primary py-3 px-6 text-sm">
                  Browse Marketplace
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {models.map((model, i) => {
                  const info = rentalInfo(model);
                  return (
                    <motion.div
                      key={model.id}
                      initial={{ opacity: 0, y: 20 }}
                      animate={{ opacity: 1, y: 0 }}
                      transition={{ delay: i * 0.05 }}
                      className={cn(
                        "group glass-card p-6 hover:border-brand-500/30 hover:-translate-y-1 transition-all duration-300",
                        info.expired && "opacity-60 border-white/5"
                      )}
                    >
                      <div className="flex items-start gap-4 mb-4">
                        <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-brand-900/40 to-purple-900/40 flex items-center justify-center text-3xl flex-shrink-0">
                          {getCategoryIcon(model.category)}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center gap-2 flex-wrap mb-1">
                            <span className={cn("badge text-xs", getCategoryColor(model.category))}>
                              {model.category.toUpperCase()}
                            </span>
                            <span className={cn("badge text-xs", info.color)}>{info.label}</span>
                          </div>
                          <Link href={`/marketplace/${model.slug}`} className="text-white font-semibold hover:text-brand-300 transition-colors line-clamp-1">
                            {model.name}
                          </Link>
                          <p className="text-white/40 text-xs mt-0.5 line-clamp-2">{model.short_description}</p>
                        </div>
                      </div>

                      <div className="flex items-center gap-4 mb-4 text-xs text-white/30">
                        <span className="flex items-center gap-1">
                          <Star className="w-3 h-3 text-amber-400 fill-amber-400" />{model.average_rating.toFixed(1)}
                        </span>
                        <span className="flex items-center gap-1">
                          <Download className="w-3 h-3" />{formatNumber(model.total_downloads)}
                        </span>
                        <span className="flex items-center gap-1">
                          <Clock className="w-3 h-3" />{new Date(model.purchased_at).toLocaleDateString()}
                        </span>
                      </div>

                      <div className="flex flex-wrap gap-1.5 mb-4">
                        {model.input_types.map((t) => (
                          <span key={`in-${t}`} className="text-[10px] px-2 py-0.5 rounded-full bg-brand-500/10 text-brand-300">{t}</span>
                        ))}
                        {model.output_types.map((t) => (
                          <span key={`out-${t}`} className="text-[10px] px-2 py-0.5 rounded-full bg-purple-500/10 text-purple-300">↳ {t}</span>
                        ))}
                      </div>

                      <div className="flex items-center justify-between mb-3">
                        <span className="text-xs text-white/30">by {model.developer_name}</span>
                      </div>

                      <div className="flex gap-2">
                        {info.expired ? (
                          <>
                            <Link
                              href={`/marketplace/${model.slug}`}
                              className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl bg-amber-600 hover:bg-amber-500 text-white text-sm font-medium transition-all"
                            >
                              <RefreshCw className="w-4 h-4" />
                              Re-rent
                            </Link>
                            <button
                              onClick={() => handleRemoveRental(model.id, model.name)}
                              className="p-2.5 rounded-xl bg-white/5 hover:bg-red-500/10 text-white/40 hover:text-red-400 transition-all"
                              title="Remove"
                            >
                              <X className="w-4 h-4" />
                            </button>
                          </>
                        ) : (
                          <>
                            <button
                              onClick={() => setActiveSandbox(model)}
                              className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-xl bg-brand-600 hover:bg-brand-500 text-white text-sm font-medium transition-all"
                            >
                              <Play className="w-4 h-4" />
                              Use Model
                            </button>
                            <Link
                              href={`/marketplace/${model.slug}`}
                              className="p-2.5 rounded-xl bg-white/5 hover:bg-white/10 text-white/40 hover:text-white transition-all"
                              title="More details"
                            >
                              <ExternalLink className="w-4 h-4" />
                            </Link>
                            {model.purchase_type === "rent" && (
                              <button
                                onClick={() => handleRemoveRental(model.id, model.name)}
                                className="p-2.5 rounded-xl bg-white/5 hover:bg-red-500/10 text-white/40 hover:text-red-400 transition-all"
                                title="Remove from library"
                              >
                                <X className="w-4 h-4" />
                              </button>
                            )}
                          </>
                        )}
                      </div>
                    </motion.div>
                  );
                })}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}
