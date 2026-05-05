"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Star, Trash2, MessageSquare, Search } from "lucide-react";
import api from "@/lib/api";
import { formatDate, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

interface AdminReview {
  id: string;
  rating: number;
  comment: string | null;
  is_anonymous: boolean;
  user_id: string;
  user_name: string;
  model_id: string;
  model_name: string;
  created_at: string;
}

export default function AdminReviewsPage() {
  const [reviews, setReviews] = useState<AdminReview[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [ratingFilter, setRatingFilter] = useState<number | null>(null);

  useEffect(() => { fetchReviews(); }, []);

  const fetchReviews = async () => {
    setLoading(true);
    try {
      const { data } = await api.get("/admin/reviews");
      setReviews(data);
    } catch {} finally { setLoading(false); }
  };

  const deleteReview = async (id: string) => {
    if (!confirm("Delete this review? This cannot be undone.")) return;
    try {
      await api.delete(`/admin/reviews/${id}`);
      setReviews((r) => r.filter((x) => x.id !== id));
      toast("Review deleted", "success");
    } catch { toast("Failed to delete review", "error"); }
  };

  const filtered = reviews.filter((r) => {
    const matchesSearch = !search || r.user_name.toLowerCase().includes(search.toLowerCase()) ||
      r.model_name.toLowerCase().includes(search.toLowerCase()) ||
      (r.comment || "").toLowerCase().includes(search.toLowerCase());
    const matchesRating = !ratingFilter || r.rating === ratingFilter;
    return matchesSearch && matchesRating;
  });

  const avgRating = reviews.length > 0 ? (reviews.reduce((s, r) => s + r.rating, 0) / reviews.length).toFixed(1) : "0";

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 bg-white/5 rounded-xl w-48 animate-pulse" />
        {[1, 2, 3].map((i) => <div key={i} className="h-20 bg-white/5 rounded-xl animate-pulse" />)}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Reviews</h1>
        <p className="text-white/40 text-sm mt-1">Manage user reviews across all models</p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: "Total Reviews", value: reviews.length, color: "text-white" },
          { label: "Average Rating", value: `${avgRating} ★`, color: "text-amber-400" },
          { label: "5-Star Reviews", value: reviews.filter((r) => r.rating === 5).length, color: "text-emerald-400" },
          { label: "1-Star Reviews", value: reviews.filter((r) => r.rating === 1).length, color: "text-red-400" },
        ].map((s) => (
          <div key={s.label} className="bg-white/[0.03] border border-white/[0.06] rounded-xl p-4">
            <p className={cn("text-2xl font-bold", s.color)}>{s.value}</p>
            <p className="text-white/40 text-xs mt-0.5">{s.label}</p>
          </div>
        ))}
      </div>

      <div className="bg-white/[0.03] border border-white/[0.06] rounded-2xl p-6">
        {/* Filters */}
        <div className="flex flex-col sm:flex-row gap-3 mb-5">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-white/30" />
            <input
              type="text" value={search} onChange={(e) => setSearch(e.target.value)}
              placeholder="Search by user, model, or comment..."
              className="input pl-10 text-sm h-10"
            />
          </div>
          <div className="flex gap-1 p-0.5 rounded-lg bg-white/5 border border-white/[0.08]">
            <button onClick={() => setRatingFilter(null)}
              className={cn("px-3 py-1.5 rounded-md text-xs font-medium transition-all",
                !ratingFilter ? "bg-brand-600 text-white" : "text-white/40 hover:text-white")}>
              All
            </button>
            {[5, 4, 3, 2, 1].map((n) => (
              <button key={n} onClick={() => setRatingFilter(ratingFilter === n ? null : n)}
                className={cn("px-3 py-1.5 rounded-md text-xs font-medium transition-all",
                  ratingFilter === n ? "bg-brand-600 text-white" : "text-white/40 hover:text-white")}>
                {n}★
              </button>
            ))}
          </div>
        </div>

        <h2 className="text-white font-semibold text-lg flex items-center gap-2 mb-4">
          <MessageSquare className="w-5 h-5 text-brand-400" />
          Reviews ({filtered.length})
        </h2>

        {filtered.length === 0 ? (
          <div className="text-center py-12">
            <Star className="w-14 h-14 text-amber-400/20 mx-auto mb-3" />
            <p className="text-white/40 text-lg">No reviews found</p>
          </div>
        ) : (
          <div className="space-y-3">
            {filtered.map((r) => (
              <div key={r.id} className="p-4 rounded-xl bg-white/[0.02] border border-white/[0.04] hover:border-white/[0.08] transition-all">
                <div className="flex items-start justify-between gap-4">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-1 flex-wrap">
                      <div className="flex items-center gap-0.5">
                        {[1, 2, 3, 4, 5].map((s) => (
                          <Star key={s} className={cn("w-4 h-4", s <= r.rating ? "text-amber-400 fill-amber-400" : "text-white/10")} />
                        ))}
                      </div>
                      <span className="text-white text-sm font-medium">{r.user_name}</span>
                      {r.is_anonymous && <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-white/5 text-white/30">anon</span>}
                      <span className="text-white/20">→</span>
                      <span className="text-white/60 text-sm">{r.model_name}</span>
                    </div>
                    {r.comment && (
                      <p className="text-white/50 text-sm mt-1">{r.comment}</p>
                    )}
                    <p className="text-white/20 text-xs mt-2">{formatDate(r.created_at)}</p>
                  </div>
                  <button
                    onClick={() => deleteReview(r.id)}
                    className="p-2 rounded-lg hover:bg-red-500/10 text-white/20 hover:text-red-400 transition-all flex-shrink-0"
                    title="Delete review"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
