"use client";

import { useState } from "react";

export function CopyCommand({ command, size = "lg" }: { command: string; size?: "lg" | "sm" }) {
  const [copied, setCopied] = useState(false);

  async function copy() {
    try {
      await navigator.clipboard.writeText(command);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      /* clipboard blocked — user can still select the text */
    }
  }

  return (
    <div
      className={`group flex w-full items-center gap-3 rounded-xl border border-white/10 bg-ink-950/90 font-mono shadow-[0_0_0_1px_rgba(198,241,53,0)] transition hover:border-done/40 ${
        size === "lg" ? "p-1.5 pl-4 text-[13px]" : "p-1 pl-3 text-[12px]"
      }`}
    >
      <span className="select-none text-done">$</span>
      <code className="min-w-0 flex-1 overflow-x-auto whitespace-nowrap py-2 text-zinc-200 [scrollbar-width:none]">
        {command}
      </code>
      <button
        type="button"
        onClick={copy}
        aria-label="Copy command"
        className={`shrink-0 rounded-lg font-sans font-medium transition ${
          size === "lg" ? "px-3.5 py-2 text-[13px]" : "px-2.5 py-1.5 text-[12px]"
        } ${copied ? "bg-done text-ink-950" : "bg-white/[0.06] text-zinc-200 hover:bg-white/[0.12]"}`}
      >
        {copied ? "Copied ✓" : "Copy"}
      </button>
    </div>
  );
}
