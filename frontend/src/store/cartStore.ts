import { create } from "zustand";

export interface CartItem {
  modelId: string;
  name: string;
  slug: string;
  price: number;
  salePrice: number | null;
  category: string;
  thumbnailUrl: string | null;
  developerName: string;
}

interface CartState {
  items: CartItem[];
  addItem: (item: CartItem) => void;
  removeItem: (modelId: string) => void;
  clearCart: () => void;
  isInCart: (modelId: string) => boolean;
  total: (useSale?: boolean) => number;
  count: () => number;
  loadFromStorage: () => void;
}

const STORAGE_KEY = "ai_market_cart";

export const useCartStore = create<CartState>((set, get) => ({
  items: [],

  loadFromStorage: () => {
    if (typeof window === "undefined") return;
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        set({ items: JSON.parse(raw) });
      }
    } catch {}
  },

  addItem: (item: CartItem) => {
    const current = get().items;
    if (current.find((i) => i.modelId === item.modelId)) return;
    const next = [...current, item];
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    set({ items: next });
  },

  removeItem: (modelId: string) => {
    const next = get().items.filter((i) => i.modelId !== modelId);
    localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    set({ items: next });
  },

  clearCart: () => {
    localStorage.removeItem(STORAGE_KEY);
    set({ items: [] });
  },

  isInCart: (modelId: string) => {
    return get().items.some((i) => i.modelId === modelId);
  },

  total: (useSale?: boolean) => {
    return get().items.reduce((sum, i) => {
      const p = useSale && i.salePrice ? i.salePrice : i.price;
      return sum + p;
    }, 0);
  },

  count: () => {
    return get().items.length;
  },
}));
