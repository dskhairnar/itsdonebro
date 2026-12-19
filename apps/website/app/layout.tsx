import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "itsdonebro — agent-first local video editing",
  description:
    "Open-source video editing ecosystem: an agent skill drives a local MCP server and Python engine to cut your footage into a finished video.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-zinc-950 text-zinc-100 antialiased">{children}</body>
    </html>
  );
}
