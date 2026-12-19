# Dependency & License Inventory

Maintainer-facing inventory. Update this file in any PR that adds, removes
or upgrades a dependency, and check the license is compatible with
Apache-2.0 (permissive licenses are fine; copyleft needs discussion first).

Last reviewed: 2026-12-20

## Engine (`engine/python/pyproject.toml`)

| Dependency | Constraint | License | Extra | Network at runtime |
|---|---|---|---|---|
| pillow | >=10 | MIT-CMU | core | No |
| pydantic | >=2 | MIT | core | No |
| faster-whisper | >=1 | MIT | `transcribe` | Downloads model from Hugging Face on first use |
| scenedetect[opencv] | >=0.6 | BSD-3-Clause (+ opencv-python Apache-2.0) | `scenes` | No |
| pytest | >=8 | MIT | `dev` | No |

Build backend: hatchling (MIT).

## MCP server / npm package (`packages/mcp-server/package.json`)

| Dependency | License | Notes |
|---|---|---|
| @modelcontextprotocol/sdk | MIT | Transitives: MIT, ISC, BSD-2/3 (checked with `pnpm licenses list --prod`) |
| zod | MIT | |
| typescript, tsx, @types/node (dev) | Apache-2.0 / MIT | Not shipped |

## Website (`apps/website/package.json`)

| Dependency | License | Notes |
|---|---|---|
| next, react, react-dom | MIT | |
| tailwindcss, postcss, autoprefixer (dev) | MIT | |
| Geist fonts (via next/font) | OFL-1.1 | Self-hosted at build time |
| sharp / libvips (Next.js transitive) | Apache-2.0 / LGPL-3.0+ | Build-time only |

## External tools (not installed by itsdonebro)

| Tool | License | Notes |
|---|---|---|
| FFmpeg / FFprobe | LGPL or GPL, depending on build | Invoked as a subprocess, never bundled |
| Python / uv | PSF / MIT or Apache-2.0 | Runtime |
| Node.js | MIT | Runtime |

## Models

| Model | License | When |
|---|---|---|
| Systran/faster-whisper-{tiny,base,small,medium,large-v3} | MIT | First `transcribe_media` call with that size |

## How to re-check

```bash
pnpm licenses list --prod --filter itsdonebro
pnpm licenses list --prod --filter @itsdonebro/website
pip install pip-licenses && pip-licenses --from=mixed   # inside the engine venv
```
