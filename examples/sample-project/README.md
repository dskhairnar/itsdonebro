# Sample project

What a project dir looks like after a run:

```
sample-project/
├── project.json
├── source/                # the user's footage folder (referenced)
├── transcripts/           # per-clip transcripts + _merged.md
├── analysis/
│   ├── media_inventory.json
│   ├── review_report.json
│   ├── review_report.md
│   ├── storyboard.json
│   └── sheets/            # contact sheets + raw orientation frames
├── timeline/              # draft_01.json, draft_02.json...
├── assets/
│   ├── music/             # fetched/user tracks + music_bed.wav
│   ├── thumbnails/
│   └── intro.png endcard.png titleNNN.png
├── clips/                 # cut, normalized 1080p30 clips
├── previews/
├── exports/
└── logs/                  # render status json files
```
