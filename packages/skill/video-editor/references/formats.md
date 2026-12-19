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

`flip` = pixels stored upside-down (verified on raw_*.jpg, NOT the rotation
tag). `rotate` = clockwise degrees (90, 180 or 270) that make sideways
pixels upright; `"rotate": 180` is the same as `"flip": true`. Rotated
portrait footage is pillarboxed to 1920x1080. `brighten` = visibly too dark on the contact sheet. `title` = flash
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
