# JSON formats the agent writes

## edit_plan.json (input to cut_clips)

```json
{
  "blocks": [
    {"src": "VID....mp4", "flip": true, "brighten": false,
     "ranges": [[45.0, 75.0], [120.0, 140.0]],
     "slug": "wake-up",
     "chapter": ["10:45 AM", "late start. again."], "title": true}
  ],
  "endcard": true,
  "music_src": "/path/optional.mp3"
}
```

Optional per block: `"mute": true` (silence the audio, keep the stream) and
`"clean_voice": true` (denoise, compress, level the voice).

`flip` = pixels stored upside-down (verified on raw_*.jpg, NOT the rotation
tag). `brighten` = visibly too dark on the contact sheet. `title` = flash
this chapter's card at the start of the first range.

## scenes.json (input to generate_storyboard)

```json
{"scenes": [
  {"title": "Late start", "time_label": "10:45 AM",
   "clip_ids": ["clip_001"], "chapter": "late start. again.",
   "notes": "dark room, brighten applied"}
]}
```

## cards_map.json (input to render_preview --cards)

```json
{"001_wake-up.mov": "/abs/path/title001.png",
 "005_upload.mov": "/abs/path/title005.png"}
```

Maps the first cut file of each chapter to its card PNG. The renderer
overlays each card for ~3.8 s at the clip start.

## render_captioned_clip captions

```json
[{"text": "I don't need anyone.", "start": 111.6, "end": 113.6,
  "emph": ["anyone"], "hold": 1.0}]
```

`start`/`end` are when the words are spoken, in **source** seconds. `emph`
words (plain, no punctuation) glow gold. Output: a finished 1080p30 clip.

## Word timings (`*.words.json`)

`[{"start","end","text","words":[[start,end,"word"],...]}, ...]` written by
`transcribe_media(words: true)` or `transcribe_window`. Input to `snap_cuts`.
