"use client";

import { useSearchParams } from "next/navigation";
import { motion } from "framer-motion";
import { CheckCircle2, ArrowRight, Loader2, XCircle, Library } from "lucide-react";
import Link from "next/link";
import { useState, Suspense, useEffect } from "react";
import { toast } from "@/components/ui/Toaster";
import api from "@/lib/api";

function PurchaseSuccessContent() {
  const params = useSearchParams();
  const sessionId = params.get("session_id");
  const directModelName = params.get("model");

  const [verifying, setVerifying] = useState(false);
  const [verified, setVerified] = useState(false);
  const [verifyError, setVerifyError] = useState("");
  const [result, setResult] = useState<{
    purchased: number;
    models: string[];
    redirect: string;
    rental?: boolean;
    rental_period?: string;
  } | null>(null);

  useEffect(() => {
    if (sessionId && !verified && !verifyError) {
      verifySession();
    }
  }, [sessionId]);

  const verifySession = async () => {
    setVerifying(true);
    try {
      const { data } = await api.post("/payments/verify-checkout", { session_id: sessionId });
      setResult(data);
      setVerified(true);
    } catch (e: any) {
      const detail = e.response?.data?.detail || "Could not verify payment";
      setVerifyError(detail);
      toast(detail, "error");
    } finally {
      setVerifying(false);
    }
  };

  return (
    <div className="pt-24 pb-20 min-h-screen flex items-center justify-center">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/3 left-1/2 -translate-x-1/2 w-[600px] h-[400px] bg-emerald-600/10 rounded-full blur-[120px]" />
        <div className="absolute top-1/4 right-1/4 w-64 h-64 bg-brand-600/10 rounded-full blur-[80px]" />
      </div>

      <div className="max-w-lg mx-auto px-4 relative">
        <motion.div
          initial={{ opacity: 0, scale: 0.9, y: 30 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          transition={{ type: "spring", damping: 20 }}
          className="glass-card p-10 text-center"
        >
          {verifying && (
            <>
              <Loader2 className="w-12 h-12 text-brand-400 animate-spin mx-auto mb-4" />
              <h1 className="text-2xl font-bold text-white mb-2">Verifying Payment</h1>
              <p className="text-white/40 mb-6">Confirming your Stripe payment...</p>
            </>
          )}

          {verifyError && !verifying && (
            <>
              <div className="w-20 h-20 rounded-full bg-gradient-to-br from-red-500 to-rose-600 flex items-center justify-center mx-auto mb-6 shadow-lg shadow-red-600/30">
                <XCircle className="w-10 h-10 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white mb-2">Verification Failed</h1>
              <p className="text-white/50 mb-4">{verifyError}</p>
              <p className="text-white/30 text-sm mb-6">
                If you completed the payment, please contact support with your session ID.
              </p>
            </>
          )}

          {(!sessionId || verified) && !verifying && !verifyError && (
            <>
              <motion.div
                initial={{ scale: 0 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.2, type: "spring", damping: 12 }}
                className="w-20 h-20 rounded-full bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center mx-auto mb-6 shadow-lg shadow-emerald-600/30"
              >
                <CheckCircle2 className="w-10 h-10 text-white" />
              </motion.div>

              <motion.h1
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
                className="text-3xl font-bold text-white mb-2"
              >
                {result?.rental ? "Rental Confirmed!" : "Added to Your Library!"}
              </motion.h1>

              {result && result.models.length > 0 && (
                <motion.div
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                  className="mb-4"
                >
                  {result.models.map((name, i) => (
                    <p key={i} className="text-white/70 text-sm">
                      <span className="text-white font-semibold">{name}</span>
                    </p>
                  ))}
                  {result.rental && result.rental_period && (
                    <p className="text-amber-400/80 text-xs mt-1">
                      Rented for {result.rental_period} — expires on {new Date(Date.now() + (result.rental_period === "day" ? 86400000 : result.rental_period === "week" ? 604800000 : 2592000000)).toLocaleDateString()}
                    </p>
                  )}
                </motion.div>
              )}

              {directModelName && !result && (
                <motion.p
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.4 }}
                  className="text-white/50 mb-6"
                >
                  <span className="text-white font-semibold">{directModelName}</span> is now in your library
                </motion.p>
              )}

              <motion.p
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                className="text-white/50 text-sm mb-8"
              >
                {result?.rental
                  ? "You can now use this model with no limits until the rental expires. Visit My Library to manage your rentals."
                  : "You can now use this model with no limits. Run it in the sandbox, integrate the API, or explore other models."}
              </motion.p>

              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.6 }}
                className="flex flex-col sm:flex-row gap-3"
              >
                <Link href="/library" className="btn-primary flex-1 justify-center py-3 text-sm">
                  <Library className="w-4 h-4" />
                  Go to My Library
                </Link>
                <Link href="/marketplace" className="btn-outline flex-1 justify-center py-3 text-sm">
                  Browse More Models
                  <ArrowRight className="w-4 h-4" />
                </Link>
              </motion.div>
            </>
          )}
        </motion.div>
      </div>
    </div>
  );
}

export default function PurchaseSuccessPage() {
  return (
    <Suspense>
      <PurchaseSuccessContent />
    </Suspense>
  );
}
