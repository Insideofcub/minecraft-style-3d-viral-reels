# Release history

## v2.0.0 · The courtyard

First packaged release of the V2 scene. A glowing feather leads two characters from a sunset terrace to a lantern gallery.

- Render 12 camera shots with a CPU-based C++ rasterizer and Python animation controls.
- Shape Devanagari text with RAQM and build each phrase from animated blocks.
- Supply local audio, timed captions or both. The default demo is silent.
- Export a four-frame preview, a short test clip or a 34.6-second vertical H.264 video at 720 × 1280 and 30 fps.

### Try the release

[Watch the silent demo](https://raw.githubusercontent.com/Insideofcub/minecraft-style-3d-viral-reels/v2.0.0/docs/courtyard-v2.mp4) or open `docs/courtyard-v2.mp4` in the source archive. To edit it, download the source ZIP and follow the [setup guide](https://github.com/Insideofcub/minecraft-style-3d-viral-reels#quick-start) from the extracted directory, skipping the clone step.

### Limitations

The scene has a fixed 1,038-frame timeline. Users time the captions manually. Audio level drives mouth movement, so the animation does not track individual syllables.

Original code is MIT licensed. The bundled Noto font retains its separate license. No commercial music or film footage is included.
