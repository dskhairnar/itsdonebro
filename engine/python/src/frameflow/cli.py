#!/usr/bin/env python3
"""frameflow CLI — the engine's only public entrypoint.

The MCP server calls fixed subcommands here (never arbitrary shell).
Every command prints a JSON result to stdout.

    frameflow create-project NAME --source DIR --workdir DIR
    frameflow get-project PROJECT_DIR
    frameflow inspect-media PROJECT_DIR
    frameflow thumbnails PROJECT_DIR
    frameflow transcribe PROJECT_DIR [--model small] [--lang hi]
    frameflow read-transcript FILE --out transcripts/name.txt
    frameflow review PROJECT_DIR
    frameflow storyboard PROJECT_DIR --scenes scenes.json
    frameflow cut PROJECT_DIR --plan edit_plan.json
    frameflow render PROJECT_DIR [--transition fade] [--music FILE]
                     [--music-vol 0.35] [--no-duck] [--out previews/x.mp4]
    frameflow render-status PROJECT_DIR JOB_ID
    frameflow music-list DIR | music-fetch URL --out FILE
                | music-bed FILES... --dur SECONDS --out FILE
    frameflow validate-export FILE
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _emit(obj) -> None:
    print(json.dumps(obj, indent=2, default=str))


def main() -> int:
    ap = argparse.ArgumentParser(prog="frameflow")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("create-project")
    p.add_argument("name"); p.add_argument("--source", required=True)
    p.add_argument("--workdir", required=True)

    p = sub.add_parser("get-project"); p.add_argument("project")

    p = sub.add_parser("inspect-media"); p.add_argument("project")
    p = sub.add_parser("thumbnails"); p.add_argument("project")

    p = sub.add_parser("transcribe"); p.add_argument("project")
    p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)

    p = sub.add_parser("read-transcript"); p.add_argument("file")
    p.add_argument("--out", required=True)

    p = sub.add_parser("review"); p.add_argument("project")

    p = sub.add_parser("storyboard"); p.add_argument("project")
    p.add_argument("--scenes", required=True)

    p = sub.add_parser("cut"); p.add_argument("project")
    p.add_argument("--plan", required=True)

    p = sub.add_parser("render"); p.add_argument("project")
    p.add_argument("--transition", default="none")
    p.add_argument("--music", default=None)
    p.add_argument("--music-vol", type=float, default=0.35)
    p.add_argument("--no-duck", action="store_true")
    p.add_argument("--cards", default=None)
    p.add_argument("--intro", action="store_true")
    p.add_argument("--out", default=None)

    p = sub.add_parser("render-status"); p.add_argument("project"); p.add_argument("job")

    p = sub.add_parser("music-list"); p.add_argument("dir")
    p = sub.add_parser("music-fetch"); p.add_argument("url"); p.add_argument("--out", required=True)
    p = sub.add_parser("music-bed"); p.add_argument("files", nargs="+")
    p.add_argument("--dur", type=float, required=True); p.add_argument("--out", required=True)

    p = sub.add_parser("validate-export"); p.add_argument("file")

    p = sub.add_parser("make-card")
    p.add_argument("--type", choices=["intro", "chapter", "endcard"], required=True)
    p.add_argument("--time", default="")
    p.add_argument("--title", required=True)
    p.add_argument("--sub", default="")
    p.add_argument("--style", choices=["minimal", "poppins"], default="minimal")
    p.add_argument("--out", required=True)

    args = ap.parse_args()

    from frameflow.projects import project as P
    from frameflow.media import probe, frame_extractor, thumbnail_generator
    from frameflow.review import quality_checker, review_report

    if args.cmd == "create-project":
        _emit(P.create_project(args.name, args.source, args.workdir))

    elif args.cmd == "get-project":
        _emit(P.load_project(args.project))

    elif args.cmd == "inspect-media":
        m = P.load_project(args.project)
        inv = probe.inventory(Path(m["source_dir"]))
        out = Path(m["analysis_dir"]) / "media_inventory.json"
        out.write_text(json.dumps(inv, indent=2))
        _emit({"inventory": str(out), "unique": inv["unique_count"],
               "minutes": inv["total_unique_min"], "files": inv["files"]})

    elif args.cmd == "thumbnails":
        m = P.load_project(args.project)
        inv = json.loads((Path(m["analysis_dir"]) / "media_inventory.json").read_text())
        sheets = Path(m["analysis_dir"]) / "sheets"
        frames = sheets / "_frames"
        made = []
        for row in inv["files"]:
            if row["duplicate_of"]:
                continue
            name = Path(row["file"]).stem.replace(" ", "_").replace("(", "").replace(")", "")
            s = frame_extractor.contact_sheet(row["path"], sheets / f"sheet_{name}.png", frames)
            r = frame_extractor.raw_orientation_frame(row["path"], sheets / f"raw_{name}.jpg")
            made.append({"clip_id": row["clip_id"], "sheet": str(s), "raw": str(r)})
        thumbs = thumbnail_generator.thumbnails_for_inventory(
            inv, Path(m["assets_dir"]) / "thumbnails")
        _emit({"sheets": made, "thumbnails": thumbs})

    elif args.cmd == "transcribe":
        from frameflow.transcription import whisper_transcriber
        m = P.load_project(args.project)
        inv = json.loads((Path(m["analysis_dir"]) / "media_inventory.json").read_text())
        done = []
        for row in inv["files"]:
            if row["duplicate_of"]:
                continue
            name = Path(row["file"]).stem.replace(" ", "_").replace("(", "").replace(")", "")
            out = Path(m["transcripts_dir"]) / f"{name}.txt"
            if not out.exists():
                whisper_transcriber.transcribe(row["path"], out,
                                               args.model, args.lang)
            done.append(str(out))
        _emit({"transcripts": done})

    elif args.cmd == "read-transcript":
        f = Path(args.file)
        suf = f.suffix.lower()
        if suf == ".srt":
            from frameflow.transcription.srt_reader import read_srt as rd
        elif suf == ".vtt":
            from frameflow.transcription.vtt_reader import read_vtt as rd
        elif suf == ".json":
            from frameflow.transcription.json_reader import read_json as rd
        else:
            from frameflow.transcription.wispr_reader import read_txt as rd
        rows = rd(f)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text("\n".join(
            f"[{r['start']:7.1f} - {r['end']:7.1f}] {r['text']}"
            if r["start"] >= 0 else r["text"] for r in rows) + "\n")
        _emit({"imported": str(out), "segments": len(rows)})

    elif args.cmd == "review":
        m = P.load_project(args.project)
        inv = json.loads((Path(m["analysis_dir"]) / "media_inventory.json").read_text())
        reviews = []
        for row in inv["files"]:
            if row["duplicate_of"]:
                continue
            try:
                q = quality_checker.check(row["path"])
            except Exception as e:
                q = {"error": str(e)}
            reviews.append({"clip_id": row["clip_id"], "source": row["file"],
                            "duration": row["duration_s"], "resolution": row["res"],
                            "quality_checks": q, "transcript": [], "scenes": [],
                            "highlights": [], "recommended_segments": []})
        rep = review_report.build_report(inv, reviews, {})
        review_report.write_json(rep, Path(m["analysis_dir"]) / "review_report.json")
        review_report.write_markdown(rep, Path(m["analysis_dir"]) / "review_report.md")
        _emit({"report": str(Path(m["analysis_dir"]) / "review_report.json"),
               "markdown": str(Path(m["analysis_dir"]) / "review_report.md"),
               "clips": rep["unique_count"]})

    elif args.cmd == "storyboard":
        from frameflow.storyboard import storyboard as SB
        m = P.load_project(args.project)
        scenes = json.loads(Path(args.scenes).read_text())
        board = SB.build(scenes if isinstance(scenes, list) else scenes["scenes"])
        out = SB.save(board, Path(m["analysis_dir"]) / "storyboard.json")
        P.record_decision(m, "storyboard", board, approved=False)
        _emit({"storyboard": str(out)})

    elif args.cmd == "cut":
        from frameflow.editing import clip_selector, clip_cutter, timeline_builder
        m = P.load_project(args.project)
        plan = json.loads(Path(args.plan).read_text())
        cuts = clip_selector.select(plan)
        made = []
        for c in cuts:
            name = f"{c['n']:03d}_{c['slug']}.mov"
            if len([x for x in cuts if x['slug'] == c['slug']]) > 1:
                name = f"{c['n']:03d}_{c['slug']}_{c['range_i']}.mov"
            src = Path(m["source_dir"]) / c["src"]
            if not src.exists():
                src = Path(c["src"])
            dst = Path(m["clips_dir"]) / name
            clip_cutter.cut(src, dst, c["in_s"], c["out_s"],
                            c["flip"], c["brighten"])
            c["cut_file"] = str(dst)
            made.append(c)
        tl = timeline_builder.build(
            made, timeline_id=f"draft_{len(list(Path(m['timeline_dir']).glob('draft_*.json'))) + 1:02d}")
        tl_path = timeline_builder.save(
            tl, Path(m["timeline_dir"]) / f"{tl['timeline_id']}.json")
        P.record_decision(m, "cut", {"plan": plan, "clips": len(made)})
        _emit({"clips": [c["cut_file"] for c in made],
               "timeline": str(tl_path),
               "chapters": timeline_builder.chapter_marks(tl)})

    elif args.cmd == "render":
        from frameflow.rendering import preview_renderer, render_queue
        m = P.load_project(args.project)
        clips = sorted(Path(m["clips_dir"]).glob("*.mov"))
        cards = json.loads(Path(args.cards).read_text()) if args.cards else {}
        out = Path(args.out) if args.out else \
            Path(m["previews_dir"]) / "preview.mp4"
        intro = Path(m["assets_dir"]) / "intro.png" if args.intro else None
        preview_renderer.render_preview(
            clips, out, cards=cards, intro_png=intro,
            music=args.music, music_vol=args.music_vol,
            duck=not args.no_duck, transition=args.transition)
        _emit({"preview": str(out),
               "duration_s": probe.ff_duration(out)})

    elif args.cmd == "render-status":
        from frameflow.rendering import render_queue
        m = P.load_project(args.project)
        _emit(render_queue.get_status(m["logs_dir"], args.job))

    elif args.cmd == "music-list":
        from frameflow.audio.music_selector import available_tracks
        _emit({"tracks": available_tracks(args.dir)})

    elif args.cmd == "music-fetch":
        from frameflow.music.provider import DirectURL
        _emit({"file": str(DirectURL().download(args.url, args.out))})

    elif args.cmd == "music-bed":
        from frameflow.music.bed import build_bed
        _emit({"bed": str(build_bed([Path(f) for f in args.files],
                                    args.dur, args.out))})

    elif args.cmd == "validate-export":
        from frameflow.rendering.final_renderer import validate_export
        _emit(validate_export(args.file))

    elif args.cmd == "make-card":
        from frameflow.transitions import cards
        if args.type == "chapter":
            out = cards.chapter_card(args.out, args.time, args.title, args.style)
        else:
            out = cards.full_card(args.out, args.title, args.sub, args.style)
        _emit({"card": str(out)})

    return 0


if __name__ == "__main__":
    sys.exit(main())
