import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "PRIMA Matchmaker — University-to-Industry Research & Patent RAG",
  description: "Semantic RAG matchmaker connecting university research and patents with industrial R&D needs.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
