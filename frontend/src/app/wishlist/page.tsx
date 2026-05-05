"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { Heart, ArrowRight, Clock, Star, ShoppingCart, Trash2 } from "lucide-react";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";
import { useCartStore } from "@/store/cartStore";
import { formatPrice, getCategoryIcon, cn } from "@/lib/utils";
import { toast } from "@/components/ui/Toaster";

interface WishlistItem {
  id: string;
  model_id: string;
  model_name: string;
  model_slug: string;
  price: number;
  sale_price: number | null;
  sale_end: string | null;
  thumbnail_url: string | null;
  category: string;
  average_rating: number;
  created_at: string;
}

function timeLeft(saleEnd: string | null): string {
  if (!saleEnd) return "";
  const diff = new Date(saleEnd).getTime() - Date.now();
  if (diff <= 0) return "";
  const days = Math.floor(diff / 86400000);
  const hours = Math.floor((diff % 86400000) / 3600000);
  if (days > 0) return `${days}d ${hours}h left`;
  return `${hours}h ${Math.floor((diff % 3600000) / 60000)}m left`;
}

export default function WishlistPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const addItem = useCartStore((s) => s.addItem);
  const [items, setItems] = useState<WishlistItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadFromStorage();
    if (!useAuthStore.getState().user) {
      router.push("/auth/login");
      return;
    }
    fetchWishlist();
  }, []);

  const fetchWishlist = async () => {
    try {
      const { data } = await api.get("/wishlist");
      setItems(data);
    } catch {
      toast("Failed to load wishlist", "error");
    } finally {
      setLoading(false);
    }
  };

  const removeItem = async (modelId: string) => {
    try {
      await api.post(`/wishlist/toggle/${modelId}`);
      setItems((prev) => prev.filter((i) => i.model_id !== modelId));
      toast("Removed from wishlist", "info");
    } catch {
      toast("Failed to remove", "error");
    }
  };

  const addToCart = (item: WishlistItem) => {
    addItem({
      modelId: item.model_id,
      name: item.model_name,
      slug: item.model_slug,
      price: item.price,
      salePrice: item.sale_price,
      category: item.category,
      thumbnailUrl: item.thumbnail_url,
      developerName: "",
    });
    toast("Added to cart", "success");
  };

  if (!user) return null;

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-4xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white flex items-center gap-3">
              <Heart className="w-7 h-7 text-red-400" />
              Wishlist
            </h1>
            <p className="text-white/40 mt-1">Models you've saved for later</p>
          </div>
        </div>

        {loading ? (
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-20 bg-white/3 rounded-xl animate-pulse" />
            ))}
          </div>
        ) : items.length === 0 ? (
          <div className="text-center py-16">
            <Heart className="w-16 h-16 text-white/10 mx-auto mb-4" />
            <h2 className="text-xl font-semibold text-white mb-2">No saved models</h2>
            <p className="text-white/40 mb-6">Click the heart icon on any model to save it here.</p>
            <Link href="/marketplace" className="btn-primary py-2.5 px-5 text-sm">
              Browse Marketplace
              <ArrowRight className="w-4 h-4" />
            </Link>
          </div>
        ) : (
          <div className="space-y-3">
            {items.map((item) => {
              const effectivePrice = item.sale_price ? item.sale_price : item.price;
              const onSale = item.sale_price ? true : false;
              return (
                <motion.div
                  key={item.id}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="glass-card p-4 flex items-center gap-4"
                >
                  <Link href={`/marketplace/${item.model_slug}`} className="w-14 h-14 rounded-xl bg-gradient-to-br from-brand-900/40 to-purple-900/40 flex items-center justify-center text-2xl flex-shrink-0">
                    {getCategoryIcon(item.category)}
                  </Link>
                  <div className="flex-1 min-w-0">
                    <Link href={`/marketplace/${item.model_slug}`} className="text-white font-medium hover:text-brand-300 transition-colors line-clamp-1">
                      {item.model_name}
                    </Link>
                    <div className="flex items-center gap-2 mt-0.5">
                      <span className="flex items-center gap-1 text-xs text-white/30">
                        <Star className="w-3 h-3 text-amber-400 fill-amber-400" />
                        {item.average_rating.toFixed(1)}
                      </span>
                      {onSale && item.sale_end && (
                        <span className="flex items-center gap-1 text-xs text-amber-400">
                          <Clock className="w-3 h-3" />
                          {timeLeft(item.sale_end)}
                        </span>
                      )}
                    </div>
                  </div>
                  <div className="text-right flex-shrink-0">
                    {onSale ? (
                      <>
                        <span className="text-xs text-white/30 line-through block">{formatPrice(item.price)}</span>
                        <span className="font-bold text-amber-400">{formatPrice(effectivePrice)}</span>
                      </>
                    ) : (
                      <span className={cn("font-bold", item.price === 0 ? "text-emerald-400" : "text-white")}>
                        {formatPrice(item.price)}
                      </span>
                    )}
                  </div>
                  <div className="flex items-center gap-1 flex-shrink-0">
                    {item.price > 0 && (
                      <button
                        onClick={() => addToCart(item)}
                        className="p-2 rounded-lg hover:bg-brand-500/10 text-white/40 hover:text-brand-400 transition-all"
                        title="Add to cart"
                      >
                        <ShoppingCart className="w-4 h-4" />
                      </button>
                    )}
                    <button
                      onClick={() => removeItem(item.model_id)}
                      className="p-2 rounded-lg hover:bg-red-500/10 text-white/30 hover:text-red-400 transition-all"
                      title="Remove from wishlist"
                    >
                      <Trash2 className="w-4 h-4" />
                    </button>
                  </div>
                </motion.div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
