import type { Config } from "tailwindcss";

export default {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        ink: {
          950: "#07080a",
          900: "#0c0d10",
          850: "#111318",
          800: "#16181e",
          700: "#20232b",
          600: "#2c303a",
        },
        done: {
          DEFAULT: "#c6f135",
          dim: "#9fc31f",
          glow: "rgba(198,241,53,0.18)",
        },
        clip: {
          violet: "#8b7cf6",
          sky: "#4cc3f0",
          amber: "#f5b544",
          rose: "#f06c8b",
          lime: "#c6f135",
        },
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(6px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        blink: { "0%,100%": { opacity: "1" }, "50%": { opacity: "0.25" } },
        playhead: { "0%": { left: "0%" }, "100%": { left: "100%" } },
      },
      animation: {
        "fade-up": "fade-up 360ms cubic-bezier(.2,.7,.2,1) both",
        blink: "blink 1.4s ease-in-out infinite",
      },
    },
  },
  plugins: [],
} satisfies Config;
