#!/usr/bin/env python3
"""frameflow CLI — the engine's only public entrypoint.

The MCP server calls fixed subcommands here (never arbitrary shell).
Every command prints a JSON result to stdout.

    frameflow create-project NAME --source DIR --workdir DIR
    frameflow get-project PROJECT_DIR
    frameflow inspect-media PROJECT_DIR
    frameflow thumbnails PROJECT_DIR
    frameflow transcribe PROJECT_DIR [--model small] [--lang hi]
                         [--profile default|mixed] [--words]
    frameflow transcribe-window FILE --start S --end E --out FILE [--words]
    frameflow snap-cuts WORDS_JSON --start S --end E
    frameflow find-silences FILE [--min 0.4] [--db -35]
    frameflow captions SPEC_JSON            # animated key-line captions
    frameflow title-card SPEC_JSON --out FILE
    frameflow qa-sheet FILE --out sheet.png [--joins 12.5,40]
    frameflow read-transcript FILE --out transcripts/name.txt
    frameflow review PROJECT_DIR
    frameflow storyboard PROJECT_DIR --scenes scenes.json
    frameflow cut PROJECT_DIR --plan edit_plan.json
    frameflow render PROJECT_DIR [--transition fade] [--music FILE]
                     [--music-vol 0.35] [--no-duck] [--out previews/x.mp4]
    frameflow render-status PROJECT_DIR JOB_ID
    frameflow music-list DIR | music-fetch URL --out FILE --license-name N --license-url U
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
    p.add_argument("--profile", choices=["default", "mixed"], default="default")
    p.add_argument("--words", action="store_true")

    p = sub.add_parser("transcribe-window"); p.add_argument("file")
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)
    p.add_argument("--profile", choices=["default", "mixed"], default="default")
    p.add_argument("--words", action="store_true")

    p = sub.add_parser("snap-cuts"); p.add_argument("words")
    p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True)
    p.add_argument("--min-gap", type=float, default=0.6)

    p = sub.add_parser("find-silences"); p.add_argument("file")
    p.add_argument("--min", type=float, default=0.4)
    p.add_argument("--db", type=float, default=-35.0)

    p = sub.add_parser("captions"); p.add_argument("spec")
    p = sub.add_parser("title-card"); p.add_argument("spec")
    p.add_argument("--out", required=True); p.add_argument("--dur", type=float, default=7.0)

    p = sub.add_parser("qa-sheet"); p.add_argument("file")
    p.add_argument("--out", required=True); p.add_argument("--joins", default="")

    p = sub.add_parser("read-transcript"); p.add_argument("file")
    p.add_argument("--out", required=True)

    p = sub.add_parser("review"); p.add_argument("project")

    p = sub.add_parser("analyze"); p.add_argument("project")
    p.add_argument("--scenes", action="store_true", help="also run scene detection")
    p.add_argument("--model", default="small"); p.add_argument("--lang", default=None)
    p.add_argument("--no-transcribe", action="store_true")

    p = sub.add_parser("summary"); p.add_argument("project")

    p = sub.add_parser("clip-details"); p.add_argument("project")
    p.add_argument("clip_id")

    p = sub.add_parser("transcript-excerpt"); p.add_argument("project")
    p.add_argument("clip_name"); p.add_argument("--start", type=float, required=True)
    p.add_argument("--end", type=float, required=True)

    p = sub.add_parser("storyboard"); p.add_argument("project")
    p.add_argument("--scenes", required=True)

    p = sub.add_parser("cut"); p.add_argument("project")
    p.add_argument("--plan", required=True)

    p = sub.add_parser("render"); p.add_argument("project")
    p.add_argument("--transition", default="none")
    p.add_argument("--music", default=None)
    p.add_argument("--music-vol", type=float, default=0.35)
    p.add_argument("--no-duck", action="store_true")
    p.add_argument("--xfade-dur", type=float, default=0.4)
    p.add_argument("--cards", default=None)
    p.add_argument("--intro", action="store_true")
    p.add_argument("--out", default=None)

    p = sub.add_parser("render-status"); p.add_argument("project"); p.add_argument("job")

    p = sub.add_parser("music-list"); p.add_argument("dir")
    p = sub.add_parser("music-fetch"); p.add_argument("url"); p.add_argument("--out", required=True)
    p.add_argument("--license-name", required=True)
    p.add_argument("--license-url", required=True)
    p.add_argument("--provider", default=None)
    p.add_argument("--source-url", default=None, help="the track's page (not the mp3)")
    p.add_argument("--track-id", default=None)
    p.add_argument("--attribution-required", action="store_true")
    p.add_argument("--attribution-text", default=None)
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
                whisper_transcriber.transcribe(row["path"], out, args.model,
                                               args.lang, args.profile, args.words)
            done.append(str(out))
        _emit({"transcripts": done})

    elif args.cmd == "transcribe-window":
        from frameflow.transcription import whisper_transcriber
        rows = whisper_transcriber.transcribe(
            args.file, args.out, args.model, args.lang, args.profile, args.words,
            window=(args.start, args.end))
        _emit({"transcript": args.out, "segments": len(rows),
               "words_file": str(Path(args.out).with_suffix(".words.json"))
               if args.words else None})

    elif args.cmd == "snap-cuts":
        from frameflow.editing import snap
        data = json.loads(Path(args.words).read_text())
        words = snap.flatten_words(data) if data and isinstance(data[0], dict) else data
        s, e = snap.snap_range(args.start, args.end, words, args.min_gap)
        _emit({"start": s, "end": e})

    elif args.cmd == "find-silences":
        from frameflow.editing import silence
        sil = silence.find_silences(args.file, args.min, args.db)
        _emit({"silences": sil, "keep": silence.keep_ranges(
            probe.ff_duration(args.file), sil)})

    elif args.cmd == "captions":
        from frameflow.captions import animated
        spec = json.loads(Path(args.spec).read_text())
        out = animated.render_captioned(
            spec["src"], spec["start"], spec["end"], spec.get("captions", []),
            spec["out"], grade=spec.get("grade", "warm"),
            push_in=spec.get("push_in", True),
            clean_voice=spec.get("clean_voice", True), mute=spec.get("mute", False))
        _emit({"clip": str(out), "duration_s": probe.ff_duration(out)})

    elif args.cmd == "title-card":
        from frameflow.captions import animated
        spec = json.loads(Path(args.spec).read_text())
        lines = spec["lines"] if isinstance(spec, dict) else spec
        out = animated.render_title_card(args.out, lines, args.dur)
        _emit({"clip": str(out)})

    elif args.cmd == "qa-sheet":
        from frameflow.rendering.export_validator import qa_sheet
        joins = [float(x) for x in args.joins.split(",") if x.strip()]
        _emit({"sheet": str(qa_sheet(args.file, args.out, joins))})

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

    elif args.cmd == "analyze":
        # PASS 1 — fully local analysis, no agent involved:
        # inventory → transcripts (cached by file hash) → scenes → scene
        # frames → quality → review report → Level-3 summary.
        from frameflow.storage.cache import Cache
        from frameflow.intelligence import context_builder, story_candidates
        m = P.load_project(args.project)
        cache = Cache(Path(m["project_dir"]) / ".cache")
        inv = probe.inventory(Path(m["source_dir"]))
        (Path(m["analysis_dir"]) / "media_inventory.json").write_text(
            json.dumps(inv, indent=2))

        transcripts: dict[str, list[dict]] = {}
        if not args.no_transcribe:
            from frameflow.transcription import whisper_transcriber
            from frameflow.transcription.transcript_index import parse_txt
            for row in inv["files"]:
                if row["duplicate_of"]:
                    continue
                name = Path(row["file"]).stem.replace(" ", "_").replace("(", "").replace(")", "")
                out = Path(m["transcripts_dir"]) / f"{name}.txt"
                settings = {"model": args.model, "lang": args.lang,
                            "profile": "default"}
                segs, hit = cache.get_or_compute(
                    "transcripts", row["md5"], settings,
                    lambda r=row, o=out: whisper_transcriber.transcribe(
                        r["path"], o, args.model, args.lang))
                if hit and out.exists():
                    segs = parse_txt(out)
                transcripts[row["clip_id"]] = segs

        all_scenes: dict[str, list[float]] = {}
        if args.scenes:
            from frameflow.media import scene_detector, frame_extractor
            sheets = Path(m["analysis_dir"]) / "sheets"
            for row in inv["files"]:
                if row["duplicate_of"]:
                    continue
                settings = {"threshold": 27.0}
                bounds, _ = cache.get_or_compute(
                    "scenes", row["md5"], settings,
                    lambda r=row: scene_detector.detect_scenes(r["path"]))
                all_scenes[row["clip_id"]] = bounds
                name = Path(row["file"]).stem.replace(" ", "_").replace("(", "").replace(")", "")
                frame_extractor.scene_frames(row["path"], bounds,
                                             sheets / "scenes", name)

        reviews = []
        for row in inv["files"]:
            if row["duplicate_of"]:
                continue
            q, _ = cache.get_or_compute(
                "quality", row["md5"], {},
                lambda r=row: quality_checker.check(r["path"]))
            cid = row["clip_id"]
            reviews.append({"clip_id": cid, "source": row["file"],
                            "duration": row["duration_s"], "resolution": row["res"],
                            "scenes": all_scenes.get(cid, []),
                            "quality_checks": q,
                            "speech_candidates": story_candidates.speech_candidates(
                                transcripts.get(cid, [])),
                            "transcript": [], "highlights": [],
                            "recommended_segments": []})
        rep = review_report.build_report(inv, reviews, transcripts)
        review_report.write_json(rep, Path(m["analysis_dir"]) / "review_report.json")
        review_report.write_markdown(rep, Path(m["analysis_dir"]) / "review_report.md")

        sb_path = Path(m["analysis_dir"]) / "storyboard.json"
        board = json.loads(sb_path.read_text()) if sb_path.exists() else None
        summary = context_builder.build_project_summary(inv, rep, transcripts, board)
        s_path = context_builder.save_summary(
            summary, Path(m["analysis_dir"]) / "project_summary.json")
        _emit({"summary": str(s_path), "clips": summary["video_count"],
               "minutes": summary["total_duration_min"],
               "warnings": len(summary["quality_warnings"])})

    elif args.cmd == "summary":
        m = P.load_project(args.project)
        _emit(json.loads((Path(m["analysis_dir"]) / "project_summary.json").read_text()))

    elif args.cmd == "clip-details":
        m = P.load_project(args.project)
        rep = json.loads((Path(m["analysis_dir"]) / "review_report.json").read_text())
        rec = next((c for c in rep["clips"] if c["clip_id"] == args.clip_id), None)
        if rec is None:
            _emit({"error": f"unknown clip_id {args.clip_id}"})
        else:
            name = Path(rec["file"]).stem.replace(" ", "_").replace("(", "").replace(")", "")
            txt = Path(m["transcripts_dir"]) / f"{name}.txt"
            sheets_dir = Path(m["analysis_dir"]) / "sheets"
            _emit({**rec,
                   "transcript_file": str(txt) if txt.exists() else None,
                   "contact_sheet": str(sheets_dir / f"sheet_{name}.png"),
                   "raw_frame": str(sheets_dir / f"raw_{name}.jpg")})

    elif args.cmd == "transcript-excerpt":
        from frameflow.transcription import transcript_index
        m = P.load_project(args.project)
        name = Path(args.clip_name).stem.replace(" ", "_").replace("(", "").replace(")", "")
        txt = Path(m["transcripts_dir"]) / f"{name}.txt"
        if not txt.exists():
            _emit({"error": f"no transcript for {args.clip_name}"})
        else:
            rows = transcript_index.excerpt(transcript_index.parse_txt(txt),
                                            args.start, args.end)
            _emit({"excerpt": transcript_index.to_text(rows),
                   "segments": len(rows)})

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
                            c["flip"], c["brighten"],
                            mute=c.get("mute", False),
                            clean_voice=c.get("clean_voice", False))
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
            duck=not args.no_duck, transition=args.transition,
            xfade_dur=args.xfade_dur)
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
        out = DirectURL().download(args.url, args.out, license={
            "license_name": args.license_name, "license_url": args.license_url,
            "provider": args.provider, "source_url": args.source_url,
            "track_id": args.track_id,
            "attribution_required": args.attribution_required,
            "attribution_text": args.attribution_text,
        })
        from frameflow.music.provider import license_sidecar, read_license
        _emit({"file": str(out), "license_file": str(license_sidecar(out)),
               "license": read_license(out)})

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
