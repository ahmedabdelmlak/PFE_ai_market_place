"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { ShoppingCart, Trash2, ArrowLeft, ArrowRight, Loader2 } from "lucide-react";
import Link from "next/link";
import { toast } from "@/components/ui/Toaster";
import api from "@/lib/api";
import { useCartStore, CartItem } from "@/store/cartStore";
import { useAuthStore } from "@/store/authStore";
import { formatPrice, getCategoryIcon, cn } from "@/lib/utils";

export default function CartPage() {
  const router = useRouter();
  const { user, loadFromStorage } = useAuthStore();
  const { items, removeItem, clearCart, loadFromStorage: loadCart } = useCartStore();
  const [checkingOut, setCheckingOut] = useState(false);

  useEffect(() => {
    loadFromStorage();
    loadCart();
  }, []);

  const total = items.reduce((sum, i) => {
    return sum + (i.salePrice || i.price);
  }, 0);

  const handleCheckout = async () => {
    if (!user) { router.push("/auth/login"); return; }
    setCheckingOut(true);
    try {
      const { data } = await api.post("/payments/cart-checkout", {
        model_ids: items.map((i) => i.modelId),
      });
      window.location.href = data.url;
    } catch (e: any) {
      toast(e.response?.data?.detail || "Checkout failed", "error");
    } finally {
      setCheckingOut(false);
    }
  };

  if (items.length === 0) {
    return (
      <div className="pt-24 pb-20 min-h-screen flex items-center justify-center">
        <div className="text-center">
          <ShoppingCart className="w-16 h-16 text-white/10 mx-auto mb-4" />
          <h1 className="text-2xl font-bold text-white mb-2">Your Cart is Empty</h1>
          <p className="text-white/40 mb-6">Add AI models to your cart to purchase them together.</p>
          <Link href="/marketplace" className="btn-primary py-2.5 px-5 text-sm">
            Browse Marketplace
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="pt-24 pb-20 min-h-screen">
      <div className="max-w-4xl mx-auto px-4 sm:px-6">
        <div className="flex items-center justify-between mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white flex items-center gap-3">
              <ShoppingCart className="w-7 h-7 text-brand-400" />
              Shopping Cart
            </h1>
            <p className="text-white/40 mt-1">{items.length} {items.length === 1 ? "item" : "items"}</p>
          </div>
          <button
            onClick={() => { clearCart(); toast("Cart cleared", "info"); }}
            className="text-sm text-red-400 hover:text-red-300 transition-colors flex items-center gap-1.5"
          >
            <Trash2 className="w-4 h-4" />
            Clear cart
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-3">
            <AnimatePresence>
              {items.map((item) => (
                <CartItemRow key={item.modelId} item={item} onRemove={() => removeItem(item.modelId)} />
              ))}
            </AnimatePresence>
          </div>

          {/* Summary */}
          <div>
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              className="glass-card p-6 sticky top-24"
            >
              <h3 className="text-white font-semibold mb-4">Order Summary</h3>
              <div className="space-y-2 mb-4">
                {items.map((item) => (
                  <div key={item.modelId} className="flex items-center justify-between text-sm">
                    <span className="text-white/60 truncate flex-1 mr-2">{item.name}</span>
                    <span className="text-white font-medium">{formatPrice(item.salePrice || item.price)}</span>
                  </div>
                ))}
              </div>
              <div className="border-t border-white/10 pt-3 flex items-center justify-between">
                <span className="text-white font-medium">Total</span>
                <span className="text-xl font-bold text-white">{formatPrice(total)}</span>
              </div>
              <button
                onClick={handleCheckout}
                disabled={checkingOut}
                className="btn-primary w-full justify-center py-3 mt-4"
              >
                {checkingOut ? (
                  <><Loader2 className="w-4 h-4 animate-spin" /> Processing...</>
                ) : (
                  <><ShoppingCart className="w-4 h-4" /> Checkout ({formatPrice(total)})</>
                )}
              </button>
              <Link href="/marketplace" className="btn-outline w-full justify-center py-3 mt-3 text-sm">
                Continue Shopping
              </Link>
            </motion.div>
          </div>
        </div>
      </div>
    </div>
  );
}

function CartItemRow({ item, onRemove }: { item: CartItem; onRemove: () => void }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, x: 50 }}
      className="glass-card p-4 flex items-center gap-4"
    >
      <Link href={`/marketplace/${item.slug}`} className="w-14 h-14 rounded-xl bg-gradient-to-br from-brand-900/40 to-purple-900/40 flex items-center justify-center text-2xl flex-shrink-0">
        {getCategoryIcon(item.category)}
      </Link>
      <div className="flex-1 min-w-0">
        <Link href={`/marketplace/${item.slug}`} className="text-white font-medium hover:text-brand-300 transition-colors line-clamp-1">
          {item.name}
        </Link>
        <p className="text-white/40 text-xs">by {item.developerName}</p>
      </div>
      <div className="text-right flex-shrink-0">
        {item.salePrice ? (
          <>
            <span className="text-xs text-white/30 line-through mr-1">{formatPrice(item.price)}</span>
            <span className="font-bold text-amber-400">{formatPrice(item.salePrice)}</span>
          </>
        ) : (
          <span className="font-bold text-white">{formatPrice(item.price)}</span>
        )}
      </div>
      <button
        onClick={onRemove}
        className="p-2 rounded-lg hover:bg-red-500/10 text-white/30 hover:text-red-400 transition-all flex-shrink-0"
      >
        <Trash2 className="w-4 h-4" />
      </button>
    </motion.div>
  );
}
