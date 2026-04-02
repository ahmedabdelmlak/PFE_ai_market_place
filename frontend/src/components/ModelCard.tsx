import Link from "next/link";
import { Star, Download, ArrowRight } from "lucide-react";
import { AIModel } from "@/types";
import { formatPrice, formatNumber, getCategoryColor, getCategoryIcon, cn } from "@/lib/utils";

interface ModelCardProps {
  model: AIModel;
  featured?: boolean;
}

export default function ModelCard({ model, featured = false }: ModelCardProps) {
  return (
    <Link href={`/marketplace/${model.slug}`}>
      <div
        className={cn(
          "group relative glass-card p-5 hover:border-brand-500/30 transition-all duration-300 hover:-translate-y-1 hover:shadow-xl hover:shadow-brand-600/10 cursor-pointer h-full flex flex-col",
          featured && "border-brand-500/20 bg-brand-500/5"
        )}
      >
        {/* Featured badge */}
        {model.is_featured && (
          <div className="absolute top-3 right-3">
            <span className="badge-brand text-xs px-2 py-0.5">⭐ Featured</span>
          </div>
        )}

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
            <span className={cn(
              "font-bold text-sm",
              model.price === 0 ? "text-emerald-400" : "text-white"
            )}>
              {formatPrice(model.price)}
            </span>
            <ArrowRight className="w-3.5 h-3.5 text-brand-400 opacity-0 group-hover:opacity-100 -translate-x-1 group-hover:translate-x-0 transition-all" />
          </div>
        </div>

        {/* Developer */}
        <div className="flex items-center gap-2 mt-3">
          <div className="w-5 h-5 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-[10px] font-bold text-white">
            {model.developer.username[0].toUpperCase()}
          </div>
          <span className="text-xs text-white/30">{model.developer.username}</span>
        </div>
      </div>
    </Link>
  );
}
