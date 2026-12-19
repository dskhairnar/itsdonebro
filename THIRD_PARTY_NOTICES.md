# Third-Party Notices

itsdonebro's published npm package contains only itsdonebro's own code,
the bundled engine source and the editing skill. **It bundles no third-party
binaries, libraries or models.** Third-party software is installed separately
on the user's machine by npm, pip/uv or the user, under each project's own
license. The tables below list what gets installed and under which license.
Versions and the full list are tracked in [DEPENDENCIES.md](DEPENDENCIES.md).

## External programs (installed by the user)

| Software | License | How itsdonebro uses it |
|---|---|---|
| [FFmpeg / FFprobe](https://ffmpeg.org/legal.html) | LGPL-2.1+ or GPL-2.0+, **depending on how your build was configured** | Run as a separate process. Not linked or redistributed by itsdonebro |
| Python 3.10+ / [uv](https://github.com/astral-sh/uv) | PSF / Apache-2.0 or MIT | Runtime for the local engine |
| Node.js 20+ | MIT | Runtime for the MCP server |

Because itsdonebro only invokes your installed `ffmpeg` and never distributes
it, the license of your FFmpeg build applies to that build, not to
itsdonebro. If you redistribute itsdonebro **together with** an FFmpeg binary,
you must meet that binary's (L)GPL obligations.

## Python packages (installed by pip/uv into `~/.itsdonebro`)

| Package | License | When |
|---|---|---|
| Pillow | MIT-CMU (HPND) | Always |
| pydantic, pydantic-core | MIT | Always |
| faster-whisper | MIT | First transcription |
| CTranslate2 | MIT | With faster-whisper |
| tokenizers | Apache-2.0 | With faster-whisper |
| huggingface-hub | Apache-2.0 | With faster-whisper |
| PyAV (`av`) | BSD-3-Clause. Its wheels include FFmpeg libraries under LGPL | With faster-whisper |
| onnxruntime | MIT | With faster-whisper |
| NumPy | BSD-3-Clause (plus bundled 0BSD, MIT, Zlib, CC0) | With faster-whisper / scenes |
| PySceneDetect | BSD-3-Clause | Optional `scenes` extra |
| opencv-python | Apache-2.0. Its wheels include FFmpeg libraries under LGPL | Optional `scenes` extra |

## Models (downloaded on first transcription)

| Model | License | Source |
|---|---|---|
| faster-whisper (CTranslate2 conversions of OpenAI Whisper) | MIT | Hugging Face `Systran/faster-whisper-*` |

## npm packages (installed by npm with the MCP server)

All permissive. Main direct dependencies:

| Package | License |
|---|---|
| @modelcontextprotocol/sdk | MIT |
| zod | MIT |

Their transitive dependencies are MIT, ISC, BSD-2-Clause or BSD-3-Clause.

## Website (itsdonebro.dev, not part of the npm package)

Built with Next.js, React, Tailwind CSS and PostCSS (MIT). It uses the
[Geist and Geist Mono](https://github.com/vercel/geist-font) fonts (SIL Open
Font License 1.1). At build time Next.js may use `sharp` (Apache-2.0) with
libvips (LGPL-3.0-or-later); neither is shipped to visitors.

## Music and media

itsdonebro ships no music, sound effects or stock media. Tracks fetched with
`fetch_music` carry the license recorded at download time in
`<file>.license.json`. The user is responsible for complying with it.

---

If you believe a notice is missing or wrong, please open an issue.
