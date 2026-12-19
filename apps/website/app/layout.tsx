import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const sans = Geist({ subsets: ["latin"], variable: "--font-sans", display: "swap" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-mono", display: "swap" });

const title = "itsdonebro — Your footage. Your agent. Your finished film.";
const description =
  "An open-source AI video editor that runs locally. Your agent directs the edit over MCP; a local engine analyzes, cuts and renders. No footage uploads.";

export const metadata: Metadata = {
  metadataBase: new URL("https://www.itsdonebro.dev"),
  title: { default: title, template: "%s — itsdonebro" },
  description,
  openGraph: { title, description, url: "/", siteName: "itsdonebro", type: "website" },
  twitter: { card: "summary_large_image", title, description },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${sans.variable} ${mono.variable}`}>
      <body className="min-h-screen font-sans">{children}</body>
    </html>
  );
}
