import type { Metadata } from "next";
import "./globals.css";
import LayoutShell from "@/components/LayoutShell";
import { Toaster } from "@/components/ui/Toaster";

export const metadata: Metadata = {
  title: "AI Marketplace — Discover & Deploy AI Models",
  description:
    "The premier marketplace to discover, test, purchase, and deploy AI models. Built for developers and businesses.",
  keywords: ["AI", "machine learning", "models", "marketplace", "NLP", "vision"],
  themeColor: "#6366f1",
  openGraph: {
    title: "AI Marketplace",
    description: "Discover & Deploy AI Models",
    type: "website",
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body>
        <LayoutShell>{children}</LayoutShell>
        <Toaster />
      </body>
    </html>
  );
}
