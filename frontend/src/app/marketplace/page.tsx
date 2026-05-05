"use client";

import { Suspense } from "react";
import { useEffect, useState, useCallback } from "react";
import { useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { Search, X, Bot } from "lucide-react";
import api from "@/lib/api";
import { AIModel, ModelCategory } from "@/types";
import ModelCard from "@/components/ModelCard";
import { getCategoryIcon, cn } from "@/lib/utils";

const CATEGORIES: { value: ModelCategory | ""; label: string }[] = [
  { value: "", label: "All" },
  { value: "nlp", label: "NLP" },
  { value: "vision", label: "Vision" },
  { value: "audio", label: "Audio" },
  { value: "multimodal", label: "Multimodal" },
  { value: "code", label: "Code" },
  { value: "data", label: "Data" },
  { value: "other", label: "Other" },
];

const SORT_OPTIONS = [
  { value: "created_at", label: "Latest" },
  { value: "rating", label: "Top Rated" },
  { value: "downloads", label: "Most Downloads" },
  { value: "price", label: "Price" },
];

function MarketplaceInner() {
  const searchParams = useSearchParams();
  const [models, setModels] = useState<AIModel[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState(searchParams.get("search") || "");
  const [category, setCategory] = useState<ModelCategory | "">(
    (searchParams.get("category") as ModelCategory) || ""
  );
  const [sort, setSort] = useState("created_at");
  const [priceFilter, setPriceFilter] = useState<"all" | "free" | "paid">("all");
  const [featured, setFeatured] = useState(searchParams.get("featured") === "true");
  const [total, setTotal] = useState(0);
  const [purchasedIds, setPurchasedIds] = useState<Set<string>>(new Set());

  const fetchModels = useCallback(async () => {
    setLoading(true);
    try {
      const params: Record<string, string> = { sort_by: sort, limit: "24" };
      if (search) params.search = search;
      if (category) params.category = category;
      if (featured) params.featured = "true";
      if (priceFilter === "free") params.max_price = "0";
      if (priceFilter === "paid") params.min_price = "0.01";

      const [modelsRes, countRes, purchasedRes] = await Promise.all([
        api.get("/models", { params }),
        api.get("/models/count"),
        api.get("/payments/purchased-ids").catch(() => ({ data: { model_ids: [] } })),
      ]);
      setModels(modelsRes.data);
      setTotal(countRes.data.count);
      setPurchasedIds(new Set(purchasedRes.data.model_ids));
    } catch {
      setModels([]);
    } finally {
      setLoading(false);
    }
  }, [search, category, sort, priceFilter, featured]);

  useEffect(() => {
    const timer = setTimeout(fetchModels, 300);
    return () => clearTimeout(timer);
  }, [fetchModels]);

  const clearFilters = () => {
    setSearch(""); setCategory(""); setSort("created_at");
    setPriceFilter("all"); setFeatured(false);
  };
  const hasFilters = search || category || priceFilter !== "all" || featured;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-7xl mx-auto px-4 sm:px-6">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">AI Model Marketplace</h1>
          <p className="text-white/50">{total} models available · Test before you buy</p>
        </div>

        {/* Search & Filter Bar */}
        <div className="glass-card p-4 mb-6">
          <div className="flex flex-col md:flex-row gap-3">
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
              <input type="text" placeholder="Search models..." value={search}
                onChange={(e) => setSearch(e.target.value)} className="input pl-10" />
              {search && (
                <button onClick={() => setSearch("")} className="absolute right-3 top-1/2 -translate-y-1/2 text-white/30 hover:text-white/60">
                  <X className="w-4 h-4" />
                </button>
              )}
            </div>
            <select value={sort} onChange={(e) => setSort(e.target.value)} className="input md:w-44">
              {SORT_OPTIONS.map((o) => <option key={o.value} value={o.value} className="bg-[#0f0f1a]">{o.label}</option>)}
            </select>
            <div className="flex items-center gap-1 p-1 rounded-xl bg-white/5 border border-white/10">
              {(["all", "free", "paid"] as const).map((p) => (
                <button key={p} onClick={() => setPriceFilter(p)} className={cn("px-3 py-1.5 rounded-lg text-sm font-medium transition-all capitalize", priceFilter === p ? "bg-brand-600 text-white" : "text-white/50 hover:text-white")}>
                  {p}
                </button>
              ))}
            </div>
            {hasFilters && (
              <button onClick={clearFilters} className="btn-outline py-2 px-4 text-sm">
                <X className="w-4 h-4" /> Clear
              </button>
            )}
          </div>
          <div className="flex items-center gap-2 mt-3 overflow-x-auto pb-1">
            {CATEGORIES.map((cat) => (
              <button key={cat.value} onClick={() => setCategory(cat.value)}
                className={cn("flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium whitespace-nowrap transition-all border", category === cat.value ? "bg-brand-600 text-white border-brand-500" : "bg-white/5 text-white/60 border-white/10 hover:text-white hover:bg-white/10")}>
                {cat.value && <span>{getCategoryIcon(cat.value)}</span>}
                {cat.label}
              </button>
            ))}
            <button onClick={() => setFeatured(!featured)} className={cn("flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-medium whitespace-nowrap transition-all border", featured ? "bg-amber-500/20 text-amber-300 border-amber-500/30" : "bg-white/5 text-white/60 border-white/10 hover:text-white hover:bg-white/10")}>
              ⭐ Featured
            </button>
          </div>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
            {Array.from({ length: 8 }).map((_, i) => <div key={i} className="glass-card h-72 animate-pulse" />)}
          </div>
        ) : models.length === 0 ? (
          <div className="text-center py-24">
            <Bot className="w-16 h-16 text-white/10 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-white/60 mb-2">No models found</h3>
            <p className="text-white/30">Try adjusting your filters</p>
            <button onClick={clearFilters} className="btn-primary mt-6">Clear Filters</button>
          </div>
        ) : (
          <>
            <p className="text-white/30 text-sm mb-4">{models.length} results</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-5">
              {models.map((model, i) => (
                <motion.div key={model.id} initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: i * 0.03 }}>
                  <ModelCard model={model} isPurchased={purchasedIds.has(model.id)} />
                </motion.div>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default function MarketplacePage() {
  return (
    <Suspense fallback={<div className="pt-24 min-h-screen flex items-center justify-center"><div className="w-8 h-8 border-2 border-brand-500 border-t-transparent rounded-full animate-spin" /></div>}>
      <MarketplaceInner />
    </Suspense>
  );
}

