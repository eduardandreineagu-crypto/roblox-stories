# Roblox Stories — In This Town

A vertical 9:16 Roblox-style mystery short: **“In This Town… Nobody Has a Shadow.”**

## Video
- File: `videos/in-this-town-nobody-has-a-shadow.mp4`
- Runtime: about 35 seconds
- Format: MP4 (H.264 video + AAC narration), 720 × 1280
- Built as a fast-hook, escalating-mystery short with a final reveal.

## Story hook
A new arrival discovers that nobody in town has a shadow. The neighbors warn them away from the clock tower. At midnight, the truth comes out: the narrator is not the new kid — they are the one who left the shadows behind.

## Rebuild
The Python generator is in `tools/make_video.py`. It uses Pillow, NumPy, FFmpeg, and espeak. Run:

```bash
python tools/make_video.py
```

The generator writes `in-this-town.mp4` beside the script's output directory; update the output path near the top if you want it generated in the repository's `videos/` folder.

## Publishing notes
Use a platform-cleared music track if you add background music. The included narration is generated speech; check the platform's current disclosure and audio rules before publishing. This is an original fictional story, not an official Roblox production.
