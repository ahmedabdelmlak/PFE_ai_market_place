"use client";

import { useEffect, useState } from "react";
import { notFound, useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  Star, Download, ArrowLeft, ShoppingCart,
  CheckCircle2, Tag, Lock, Cpu, Users, Library,
  MessageSquare, X
} from "lucide-react";
import api from "@/lib/api";
import { AIModel, RentalOption, Review } from "@/types";
import { formatPrice, formatNumber, getCategoryColor, getCategoryIcon, formatDate, cn } from "@/lib/utils";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/components/ui/Toaster";
import Link from "next/link";

export default function ModelDetailPage({ params }: { params: { slug: string } }) {
  const router = useRouter();
  const { user } = useAuthStore();
  const [model, setModel] = useState<AIModel | null>(null);
  const [loading, setLoading] = useState(true);
  const [purchasing, setPurchasing] = useState(false);
  const [isPurchased, setIsPurchased] = useState(false);
  const [rentalPeriod, setRentalPeriod] = useState<string | null>(null); // null = buy
  const [reviews, setReviews] = useState<Review[]>([]);
  const [newReview, setNewReview] = useState({ rating: 0, comment: "", is_anonymous: false });
  const [submittingReview, setSubmittingReview] = useState(false);
  const [showReviewForm, setShowReviewForm] = useState(false);
  const [activeTab, setActiveTab] = useState<"overview" | "examples">("overview");

  useEffect(() => {
    api.get(`/models/${params.slug}`)
      .then((r) => {
        setModel(r.data);
        return r.data.id;
      })
      .then((modelId) => {
        api.get("/payments/purchased-ids")
          .then((r) => setIsPurchased(r.data.model_ids.includes(modelId)))
          .catch(() => {});
        api.get(`/reviews/${modelId}`)
          .then((r) => setReviews(r.data))
          .catch(() => {});
      })
      .catch(() => setModel(null))
      .finally(() => setLoading(false));
    useAuthStore.getState().loadFromStorage();
  }, [params.slug]);

  const handlePurchase = async () => {
    if (!user) { router.push("/auth/login"); return; }
    if (!model) return;
    setPurchasing(true);
    try {
      if (effectivePrice === 0) {
        await api.post("/payments/purchase", { model_id: model.id });
        router.push("/library");
        toast("Model added to your library!", "success");
      } else {
        const body: any = { model_id: model.id };
        if (rentalPeriod) body.rental_period = rentalPeriod;
        const { data } = await api.post("/payments/create-checkout-session", body);
        window.location.href = data.url;
      }
    } catch (e: any) {
      toast(e.response?.data?.detail || "Purchase failed", "error");
    } finally {
      setPurchasing(false);
    }
  };

  const handleSubmitReview = async () => {
    if (newReview.rating === 0) { toast("Please select a rating", "error"); return; }
    setSubmittingReview(true);
    try {
      const { data } = await api.post(`/reviews/${model!.id}`, newReview);
      setReviews((prev) => [data, ...prev]);
      setNewReview({ rating: 0, comment: "", is_anonymous: false });
      setShowReviewForm(false);
      toast("Review submitted!", "success");
    } catch (e: any) {
      toast(e.response?.data?.detail || "Failed to submit review", "error");
    } finally {
      setSubmittingReview(false);
    }
  };

  const handleDeleteReview = async (reviewId: string) => {
    if (!confirm("Delete your review?")) return;
    try {
      await api.delete(`/reviews/${reviewId}`);
      setReviews((prev) => prev.filter((r) => r.id !== reviewId));
      toast("Review deleted", "info");
    } catch (e: any) {
      toast(e.response?.data?.detail || "Failed to delete", "error");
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

  const isOnSale = model.sale_price && model.sale_price > 0 && (!model.sale_end || new Date(model.sale_end) > new Date());
  const effectivePrice = isOnSale ? model.sale_price! : model.price;

  const tabs = ["overview", "examples"] as const;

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

          {/* ─── Reviews ────────────────────────────────────── */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="glass-card p-8"
          >
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-white font-semibold flex items-center gap-2">
                <MessageSquare className="w-5 h-5 text-amber-400" />
                Reviews ({model.rating_count})
              </h3>
              {user && (isPurchased || user.role === "admin") && !showReviewForm && (
                <button onClick={() => setShowReviewForm(true)} className="btn-primary py-1.5 px-4 text-xs">
                  Write a Review
                </button>
              )}
            </div>

            {/* Review Form */}
            {showReviewForm && (
              <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }} className="mb-6 p-5 rounded-xl bg-white/[0.03] border border-white/[0.08]">
                <div className="flex items-center gap-1 mb-3">
                  {[1, 2, 3, 4, 5].map((s) => (
                    <button key={s} onClick={() => setNewReview((r) => ({ ...r, rating: s }))}>
                      <Star className={cn("w-6 h-6 transition-all", s <= newReview.rating ? "text-amber-400 fill-amber-400" : "text-white/15 hover:text-amber-400/50")} />
                    </button>
                  ))}
                  <span className="ml-2 text-sm text-white/40">{newReview.rating > 0 ? `${newReview.rating}/5` : "Rate..."}</span>
                </div>
                <textarea
                  value={newReview.comment}
                  onChange={(e) => setNewReview((r) => ({ ...r, comment: e.target.value }))}
                  placeholder="Share your experience with this model..."
                  rows={3}
                  className="input text-sm resize-none mb-3"
                />
                <div className="flex items-center justify-between">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={newReview.is_anonymous}
                      onChange={(e) => setNewReview((r) => ({ ...r, is_anonymous: e.target.checked }))}
                      className="w-4 h-4 rounded border-white/20 bg-white/5 text-brand-500"
                    />
                    <span className="text-white/40 text-xs">Post anonymously</span>
                  </label>
                  <div className="flex gap-2">
                    <button onClick={() => { setShowReviewForm(false); setNewReview({ rating: 0, comment: "", is_anonymous: false }); }} className="btn-secondary py-1.5 px-3 text-xs">Cancel</button>
                    <button onClick={handleSubmitReview} disabled={submittingReview} className="btn-primary py-1.5 px-4 text-xs">
                      {submittingReview ? <div className="w-3 h-3 border-2 border-white/30 border-t-white rounded-full animate-spin" /> : "Submit"}
                    </button>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Only purchasers hint */}
            {user && !isPurchased && user.role !== "admin" && (
              <p className="text-white/25 text-xs mb-6">Purchase or rent this model to leave a review</p>
            )}

            {/* Reviews List */}
            {reviews.length === 0 ? (
              <div className="text-center py-8">
                <MessageSquare className="w-10 h-10 text-white/5 mx-auto mb-2" />
                <p className="text-white/25 text-sm">No reviews yet. Be the first!</p>
              </div>
            ) : (
              <div className="space-y-4">
                {reviews.map((r) => (
                  <div key={r.id} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04]">
                    <div className="flex items-center justify-between mb-2">
                      <div className="flex items-center gap-3">
                        <div className="flex items-center gap-0.5">
                          {[1, 2, 3, 4, 5].map((s) => (
                            <Star key={s} className={cn("w-3.5 h-3.5", s <= r.rating ? "text-amber-400 fill-amber-400" : "text-white/10")} />
                          ))}
                        </div>
                        <span className="text-white/60 text-sm font-medium">
                          {r.is_anonymous ? "Anonymous" : (r.username || "User")}
                        </span>
                        {r.is_anonymous && <span className="text-[10px] text-white/20 bg-white/5 px-1.5 py-0.5 rounded-full">anon</span>}
                      </div>
                      <div className="flex items-center gap-3">
                        <span className="text-white/20 text-xs">{new Date(r.created_at).toLocaleDateString()}</span>
                        {(user && (r.user_id === user.id || user.role === "admin")) && (
                          <button onClick={() => handleDeleteReview(r.id)} className="text-white/15 hover:text-red-400 transition-colors" title="Delete">
                            <X className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                    {r.comment && (
                      <p className="text-white/50 text-sm leading-relaxed">{r.comment}</p>
                    )}
                  </div>
                ))}
              </div>
            )}
          </motion.div>
        </div>

          {/* ─── Sidebar ─── */}
          <div className="space-y-5 lg:sticky lg:top-24 lg:self-start"> 
            {/* Purchase Card */}
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="glass-card p-6"
            >
              {!isPurchased && (model.rental_options?.length ?? 0) > 0 && model.price > 0 && (
                <div className="mb-5">
                  <p className="text-white/40 text-xs uppercase tracking-wider mb-3">Choose option</p>
                  <div className="space-y-2">
                    <button
                      onClick={() => setRentalPeriod(null)}
                      className={cn(
                        "w-full flex items-center justify-between p-3 rounded-xl border transition-all text-sm",
                        !rentalPeriod ? "border-brand-500/50 bg-brand-500/10 text-white" : "border-white/10 bg-white/3 text-white/50 hover:text-white hover:bg-white/5"
                      )}
                    >
                      <span>Buy once</span>
                      <span className="font-bold">{formatPrice(isOnSale ? model.sale_price! : model.price)}</span>
                    </button>
                    {model.rental_options.map((opt: RentalOption) => (
                      <button
                        key={opt.period}
                        onClick={() => setRentalPeriod(opt.period)}
                        className={cn(
                          "w-full flex items-center justify-between p-3 rounded-xl border transition-all text-sm",
                          rentalPeriod === opt.period ? "border-brand-500/50 bg-brand-500/10 text-white" : "border-white/10 bg-white/3 text-white/50 hover:text-white hover:bg-white/5"
                        )}
                      >
                        <span>Rent {opt.period}ly</span>
                        <span className="font-bold">${opt.price.toFixed(2)}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {(!isPurchased || !model.rental_options?.length) && (
                <div className="text-center mb-6">
                  {isOnSale && (
                    <div className="text-lg text-white/30 line-through mb-0.5">{formatPrice(model.price)}</div>
                  )}
                  <div className={cn(
                    "text-4xl font-bold mb-1",
                    effectivePrice === 0 ? "text-emerald-400" : isOnSale ? "text-amber-400" : "text-white"
                  )}>
                    {formatPrice(effectivePrice)}
                  </div>
                  {isOnSale && model.sale_end && (
                    <div className="text-amber-400/60 text-xs flex items-center justify-center gap-1 mt-1">
                      Sale ends {new Date(model.sale_end).toLocaleDateString()}
                    </div>
                  )}
                  {model.price > 0 && !isOnSale && <p className="text-white/40 text-sm">One-time purchase</p>}
                  {model.price === 0 && <p className="text-emerald-400/60 text-sm">Forever free</p>}
                </div>
              )}

              <div className="space-y-3 mb-6">
                {[
                  isPurchased ? { icon: CheckCircle2, text: "You own this model - unlimited access" } : null,
                  { icon: CheckCircle2, text: "Lifetime license" },
                  { icon: CheckCircle2, text: "API access included" },
                  { icon: Library, text: "Use it from your library after purchase" },
                  { icon: CheckCircle2, text: "Commercial use allowed" },
                  { icon: Lock, text: "Secure license key" },
                ].filter(Boolean).map((item, i) => item && (
                  <div key={i} className={cn("flex items-center gap-2.5 text-sm", item.icon === CheckCircle2 && isPurchased && i === 0 ? "text-emerald-300" : "text-white/60")}>
                    <item.icon className={cn("w-4 h-4 flex-shrink-0", item.icon === CheckCircle2 && isPurchased && i === 0 ? "text-emerald-400" : "text-emerald-400")} />
                    {item.text}
                  </div>
                ))}
              </div>

              <button
                onClick={handlePurchase}
                disabled={purchasing || isPurchased}
                className={cn(
                  "w-full justify-center py-3.5 transition-all duration-300",
                  isPurchased
                    ? "btn-primary bg-emerald-600 hover:bg-emerald-500 border-emerald-500/30 cursor-default"
                    : effectivePrice === 0
                      ? "btn-primary"
                      : "btn-secondary"
                )}
              >
                {isPurchased ? (
                  <>
                    <CheckCircle2 className="w-5 h-5" />
                    Already Purchased
                  </>
                ) : purchasing ? (
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                ) : (
                  <>
                    <ShoppingCart className="w-5 h-5" />
                    {effectivePrice === 0
                      ? "Get for Free"
                      : rentalPeriod
                        ? `Rent ${rentalPeriod}ly for ${formatPrice(model.rental_options?.find((r: RentalOption) => r.period === rentalPeriod)?.price ?? 0)}`
                        : `Buy for ${formatPrice(effectivePrice)}`
                    }
                  </>
                )}
              </button>

              {isPurchased && (
                <Link href="/library" className="btn-outline w-full justify-center py-3 mt-2 text-sm">
                  <Library className="w-4 h-4" />
                  Open in My Library
                </Link>
              )}

              {!isPurchased && user && (
                <p className="text-center text-white/30 text-xs mt-3">
                  Purchase or rent to use it from your library.
                </p>
              )}

              {!isPurchased && !user && (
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
