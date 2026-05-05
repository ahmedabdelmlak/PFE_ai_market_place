"use client";

import { useState, useRef, Suspense } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { motion } from "framer-motion";
import { CheckCircle2, XCircle, Loader2, Mail, ArrowRight } from "lucide-react";
import Link from "next/link";
import api from "@/lib/api";
import { useAuthStore } from "@/store/authStore";

function VerifyEmailContent() {
  const params = useSearchParams();
  const router = useRouter();
  const email = params.get("email") || "";
  const { setTokens, setUser } = useAuthStore();

  const [otp, setOtp] = useState(["", "", "", "", "", ""]);
  const [status, setStatus] = useState<"input" | "verifying" | "success" | "error">("input");
  const [message, setMessage] = useState("");
  const inputsRef = useRef<(HTMLInputElement | null)[]>([]);

  const handleChange = (index: number, value: string) => {
    if (!/^\d*$/.test(value)) return;
    const newOtp = [...otp];
    newOtp[index] = value.slice(-1);
    setOtp(newOtp);
    if (value && index < 5) {
      inputsRef.current[index + 1]?.focus();
    }
    if (newOtp.every((d) => d !== "") && newOtp.join("").length === 6) {
      handleVerify(newOtp.join(""));
    }
  };

  const handleKeyDown = (index: number, e: React.KeyboardEvent) => {
    if (e.key === "Backspace" && !otp[index] && index > 0) {
      inputsRef.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e: React.ClipboardEvent) => {
    e.preventDefault();
    const pasted = e.clipboardData.getData("text").replace(/\D/g, "").slice(0, 6);
    if (pasted.length === 6) {
      const digits = pasted.split("");
      setOtp(digits);
      handleVerify(pasted);
    }
  };

  const handleVerify = async (code: string) => {
    setStatus("verifying");
    try {
      const { data } = await api.post("/auth/verify-email", {
        email,
        otp: code,
      });
      // Auto-login
      localStorage.setItem("access_token", data.access_token);
      localStorage.setItem("refresh_token", data.refresh_token);
      localStorage.setItem("user", JSON.stringify(data.user));
      setTokens(data.access_token, data.refresh_token);
      setUser(data.user);
      setStatus("success");
      setTimeout(() => router.push("/"), 1500);
    } catch (e: any) {
      setStatus("error");
      setMessage(e.response?.data?.detail || "Invalid code. Please try again.");
      setOtp(["", "", "", "", "", ""]);
      inputsRef.current[0]?.focus();
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const code = otp.join("");
    if (code.length === 6) handleVerify(code);
  };

  return (
    <div className="pt-24 pb-20 min-h-screen flex items-center justify-center">
      <div className="max-w-md mx-auto px-4">
        <motion.div
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          className="glass-card p-10 text-center"
        >
          {status === "input" && (
            <>
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center mx-auto mb-6">
                <Mail className="w-8 h-8 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white mb-2">Check your email</h1>
              <p className="text-white/40 text-sm mb-6">
                We sent a 6-digit code to <span className="text-white/70">{email}</span>
              </p>
              <form onSubmit={handleSubmit}>
                <div className="flex justify-center gap-2 mb-6" onPaste={handlePaste}>
                  {otp.map((digit, i) => (
                    <input
                      key={i}
                      ref={(el) => { inputsRef.current[i] = el; }}
                      type="text"
                      inputMode="numeric"
                      maxLength={1}
                      value={digit}
                      onChange={(e) => handleChange(i, e.target.value)}
                      onKeyDown={(e) => handleKeyDown(i, e)}
                      autoFocus={i === 0}
                      className="w-12 h-14 rounded-xl border border-white/10 bg-white/5 text-center text-xl font-bold text-white focus:border-brand-500/50 focus:outline-none transition-all"
                    />
                  ))}
                </div>
                <button
                  type="submit"
                  disabled={otp.join("").length !== 6}
                  className="btn-primary w-full py-3 disabled:opacity-50"
                >
                  Verify & Sign In
                  <ArrowRight className="w-4 h-4" />
                </button>
              </form>
              <p className="text-white/30 text-xs mt-4">
                Didn't receive the code? Check spam or{" "}
                <Link href="/auth/register" className="text-brand-400 hover:underline">try again</Link>
              </p>
            </>
          )}

          {status === "verifying" && (
            <>
              <Loader2 className="w-12 h-12 text-brand-400 animate-spin mx-auto mb-4" />
              <h1 className="text-2xl font-bold text-white mb-2">Verifying...</h1>
              <p className="text-white/40">Checking your code</p>
            </>
          )}

          {status === "success" && (
            <>
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center mx-auto mb-6">
                <CheckCircle2 className="w-8 h-8 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white mb-2">Verified!</h1>
              <p className="text-white/50">Redirecting to marketplace...</p>
            </>
          )}

          {status === "error" && (
            <>
              <div className="w-16 h-16 rounded-full bg-gradient-to-br from-red-500 to-rose-600 flex items-center justify-center mx-auto mb-6">
                <XCircle className="w-8 h-8 text-white" />
              </div>
              <h1 className="text-2xl font-bold text-white mb-2">Invalid Code</h1>
              <p className="text-white/50 mb-6">{message}</p>
              <button
                onClick={() => {
                  setStatus("input");
                  setMessage("");
                  inputsRef.current[0]?.focus();
                }}
                className="btn-outline py-2.5 px-6 text-sm"
              >
                Try Again
              </button>
            </>
          )}
        </motion.div>
      </div>
    </div>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense fallback={<div className="pt-24 min-h-screen flex items-center justify-center"><Loader2 className="w-8 h-8 animate-spin text-brand-400" /></div>}>
      <VerifyEmailContent />
    </Suspense>
  );
}
