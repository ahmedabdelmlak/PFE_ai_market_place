"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Star, Download, ArrowRight, ShoppingCart, Heart, Clock, CheckCircle2 } from "lucide-react";
import { AIModel } from "@/types";
import { formatPrice, formatNumber, getCategoryColor, getCategoryIcon, cn } from "@/lib/utils";
import { useCartStore } from "@/store/cartStore";
import { useAuthStore } from "@/store/authStore";
import { toast } from "@/components/ui/Toaster";
import api from "@/lib/api";

interface ModelCardProps {
  model: AIModel;
  featured?: boolean;
  isPurchased?: boolean;
}

function isSaleActive(model: AIModel): boolean {
  if (!model.sale_price || model.sale_price <= 0) return false;
  if (!model.sale_end) return true;
  return new Date(model.sale_end) > new Date();
}

function timeLeft(saleEnd: string | null | undefined): string {
  if (!saleEnd) return "";
  const diff = new Date(saleEnd).getTime() - Date.now();
  if (diff <= 0) return "";
  const days = Math.floor(diff / 86400000);
  const hours = Math.floor((diff % 86400000) / 3600000);
  if (days > 0) return `${days}d ${hours}h left`;
  return `${hours}h ${Math.floor((diff % 3600000) / 60000)}m left`;
}

export default function ModelCard({ model, featured = false, isPurchased = false }: ModelCardProps) {
  const router = useRouter();
  const { user } = useAuthStore();
  const addItem = useCartStore((s) => s.addItem);
  const removeItem = useCartStore((s) => s.removeItem);
  const cartItems = useCartStore((s) => s.items);
  const inCart = cartItems.some((i) => i.modelId === model.id);
  const [wishlisted, setWishlisted] = useState(false);
  const [wishlistLoading, setWishlistLoading] = useState(false);

  const activeSale = isSaleActive(model);
  const effectivePrice = activeSale ? model.sale_price! : model.price;
  const isPaid = model.price > 0;

  const handleCartClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (inCart) {
      removeItem(model.id);
      toast("Removed from cart", "info");
    } else {
      addItem({
        modelId: model.id,
        name: model.name,
        slug: model.slug,
        price: model.price,
        salePrice: activeSale ? model.sale_price! : null,
        category: model.category,
        thumbnailUrl: model.thumbnail_url || null,
        developerName: model.developer.username,
      });
      toast("Added to cart", "success");
    }
  };

  const handleWishlistClick = async (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (!user) { router.push("/auth/login"); return; }
    setWishlistLoading(true);
    try {
      const { data } = await api.post(`/wishlist/toggle/${model.id}`);
      setWishlisted(data.added);
      toast(data.message, "success");
    } catch {
      toast("Failed to update wishlist", "error");
    } finally {
      setWishlistLoading(false);
    }
  };

  return (
    <Link href={`/marketplace/${model.slug}`}>
      <div
        className={cn(
          "group relative glass-card p-5 hover:border-brand-500/30 transition-all duration-300 hover:-translate-y-1 hover:shadow-xl hover:shadow-brand-600/10 cursor-pointer h-full flex flex-col",
          featured && "border-brand-500/20 bg-brand-500/5"
        )}
      >
        {/* Top badges */}
        <div className="absolute top-3 right-3 z-10 flex items-center gap-1.5">
          {isPurchased && (
            <span className="badge-green text-xs px-2 py-0.5 flex items-center gap-1">
              <CheckCircle2 className="w-3 h-3" /> Owned
            </span>
          )}
          {model.is_featured && !isPurchased && (
            <span className="badge-brand text-xs px-2 py-0.5">⭐ Featured</span>
          )}
        </div>

        {/* Thumbnail / Icon */}
        <div className="relative mb-4 rounded-xl overflow-hidden bg-gradient-to-br from-brand-900/40 to-purple-900/40 h-36 flex items-center justify-center">
          {model.thumbnail_url ? (
            // eslint-disable-next-line @next/next/no-img-element
            <img
              src={model.thumbnail_url}
              alt={model.name}
              className="w-full h-full object-cover"
            />
          ) : (
            <span className="text-5xl">{getCategoryIcon(model.category)}</span>
          )}
          <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent" />
        </div>

        {/* Category */}
        <span className={cn("badge border text-xs mb-2 w-fit", getCategoryColor(model.category))}>
          {model.category.toUpperCase()}
        </span>

        {/* Name + description */}
        <h3 className="font-semibold text-white mb-1.5 line-clamp-1 group-hover:text-brand-300 transition-colors">
          {model.name}
        </h3>
        <p className="text-white/50 text-sm leading-relaxed line-clamp-2 flex-1">
          {model.short_description}
        </p>

        {/* Tags */}
        {model.tags.length > 0 && (
          <div className="flex flex-wrap gap-1.5 mt-3">
            {model.tags.slice(0, 3).map((tag) => (
              <span key={tag} className="text-xs px-2 py-0.5 rounded-full bg-white/5 text-white/40">
                {tag}
              </span>
            ))}
          </div>
        )}

        {/* Footer */}
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/5">
          <div className="flex items-center gap-3 text-xs text-white/40">
            <span className="flex items-center gap-1">
              <Star className="w-3.5 h-3.5 text-amber-400 fill-amber-400" />
              {model.average_rating.toFixed(1)}
              <span className="text-white/25">({formatNumber(model.rating_count)})</span>
            </span>
            <span className="flex items-center gap-1">
              <Download className="w-3.5 h-3.5" />
              {formatNumber(model.total_downloads)}
            </span>
          </div>

          <div className="flex items-center gap-2">
            {isPurchased ? (
              <span className="text-sm font-medium text-emerald-400 flex items-center gap-1">
                <CheckCircle2 className="w-3.5 h-3.5" /> Owned
              </span>
            ) : (
              <>
                <div className="flex flex-col items-end">
                  {activeSale && (
                    <span className="text-xs text-white/30 line-through">{formatPrice(model.price)}</span>
                  )}
                  <span className={cn(
                    "font-bold text-sm",
                    effectivePrice === 0 ? "text-emerald-400" : activeSale ? "text-amber-400" : "text-white"
                  )}>
                    {formatPrice(effectivePrice)}
                  </span>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-brand-400 opacity-0 group-hover:opacity-100 -translate-x-1 group-hover:translate-x-0 transition-all" />
              </>
            )}
          </div>
        </div>

        {/* Sale countdown */}
        {activeSale && model.sale_end && (
          <div className="flex items-center gap-1.5 mt-2 px-2 py-1 rounded-lg bg-amber-500/10 border border-amber-500/20">
            <Clock className="w-3 h-3 text-amber-400" />
            <span className="text-xs text-amber-400 font-medium">{timeLeft(model.sale_end)}</span>
          </div>
        )}

        {/* Developer */}
        <div className="flex items-center gap-2 mt-3">
          <div className="w-5 h-5 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-[10px] font-bold text-white">
            {model.developer.username[0].toUpperCase()}
          </div>
          <span className="text-xs text-white/30">Sold by <span className="text-white/50">{model.developer.username}</span></span>
        </div>

        {/* Action buttons overlay */}
        {!isPurchased && (
          <div className="absolute bottom-3 right-3 flex items-center gap-1.5 opacity-0 group-hover:opacity-100 transition-opacity">
            {isPaid && (
              <button
                onClick={handleCartClick}
                className={cn(
                  "p-2 rounded-lg transition-all",
                  inCart ? "bg-amber-500/20 text-amber-400" : "bg-white/5 hover:bg-white/10 text-white/50 hover:text-white"
                )}
                title={inCart ? "Remove from cart" : "Add to cart"}
              >
                <ShoppingCart className="w-3.5 h-3.5" />
              </button>
            )}
            <button
              onClick={handleWishlistClick}
              disabled={wishlistLoading}
              className={cn(
                "p-2 rounded-lg transition-all",
                wishlisted ? "bg-red-500/20 text-red-400" : "bg-white/5 hover:bg-white/10 text-white/50 hover:text-white"
              )}
              title={wishlisted ? "Remove from wishlist" : "Add to wishlist"}
            >
              <Heart className={cn("w-3.5 h-3.5", wishlisted && "fill-current")} />
            </button>
          </div>
        )}
      </div>
    </Link>
  );
}
