<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="preview.jpg">
    <img src="docs/reel.gif" width="100%" alt="Minecraft Style 3D Viral Reels. Meher and Adil follow a glowing feather through a palace at sunset, beneath animated Hindi lettering.">
  </picture>
</p>

<h1 align="center">Minecraft Style 3D Viral Reels</h1>

<p align="center">
  Make 3D lyric videos for Instagram Reels and YouTube Shorts with original voxel characters and animated Hindi text.<br>
  <strong>720 × 1280</strong> &nbsp; · &nbsp; <strong>30 fps</strong> &nbsp; · &nbsp; <strong>34.6 seconds</strong> &nbsp; · &nbsp; <strong>CPU rendering</strong>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &nbsp; / &nbsp;
  <a href="#music-and-lyrics">Music and lyrics</a> &nbsp; / &nbsp;
  <a href="#scene-guide">Scene guide</a> &nbsp; / &nbsp;
  <a href="#troubleshooting">Troubleshooting</a>
</p>

<p align="center">
  <a href="CHANGELOG.md"><img alt="Scene V2.0.0" src="https://img.shields.io/badge/Scene-v2.0.0-ffb84f?style=flat-square&amp;labelColor=261b38"></a>
  <a href="#quick-start"><img alt="Python 3.10 or newer" src="https://img.shields.io/badge/Python-3.10%2B-ffdbab?style=flat-square&amp;labelColor=261b38"></a>
  <a href="#scene-guide"><img alt="C++17 and FFmpeg" src="https://img.shields.io/badge/C%2B%2B17-FFmpeg-ffa195?style=flat-square&amp;labelColor=261b38"></a>
  <a href="LICENSE"><img alt="Code license MIT" src="https://img.shields.io/badge/Code-MIT-b7e6dc?style=flat-square&amp;labelColor=261b38"></a>
</p>

## Inside the courtyard

A golden feather floats between Meher and Adil. Its light follows their hands, the camera rises over a patterned courtyard, and the pair run through a gallery of lanterns. Each Hindi phrase assembles from small blocks as the camera moves.

**V2 includes one editable scene with 12 shots.** Python controls the characters, lettering and camera. A C++ renderer draws every frame on the CPU, and FFmpeg encodes the final MP4. You can render the full sequence without a GPU or a video editor.

**[Watch the full silent demo](https://github.com/Insideofcub/minecraft-style-3d-viral-reels/releases/download/v2.0.0/courtyard-v2.mp4)** · [Release notes](CHANGELOG.md) · [Contributing](CONTRIBUTING.md)

## Quick start

On **Ubuntu or Debian**, use Python 3.10 or newer. The first command installs Git, Make, a C++17 compiler, FFmpeg and Python virtual environment support.

```bash
sudo apt install git make g++ ffmpeg python3-venv
git clone https://github.com/Insideofcub/minecraft-style-3d-viral-reels.git
cd minecraft-style-3d-viral-reels
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make preview
```

Open `output/preview.jpg` to check the lettering and framing. Then run `make demo` for the full silent Reel.

| What you want | Command | Output |
| --- | --- | --- |
| Four stills | `make preview` | `output/preview.jpg` |
| First three seconds | `python render.py --frames 90 --output output/test.mp4` | `output/test.mp4` |
| Full silent Reel | `make demo` | `output/reel.mp4` |

## Music and lyrics

Keep your media in `local/`. Git ignores that folder and the rendered files in `output/`.

**1. Make a working copy** of the [sample captions](captions.json).

```bash
mkdir -p local
cp captions.json local/words.json
```

**2. Time the words** in `local/words.json`. Each row holds two start times in seconds followed by the two lines of text.

```json
[
  [0, 0.85, "नीला अंबर", "सुनहरी शाम"],
  [3.2, 0, "साथ", ""]
]
```

Here, **नीला अंबर** appears first. **सुनहरी शाम** joins it at 0.85 seconds. At 3.2 seconds, **साथ** replaces both lines.

- Start the first row at zero. Each new row must start later than the previous one and before 34.6 seconds.
- Use absolute times for both lines. For a single line, use `0` as the second time and `""` as the second text.
- To leave an instrumental passage clear, add a row with two empty strings.

**3. Render with sound.** Save audio you have permission to use as `local/song.m4a`, or point `--audio` at a video with an audio track.

```bash
python render.py --audio local/song.m4a \
  --captions local/words.json \
  --output output/duet.mp4
```

The renderer trims long audio or pads short audio with silence. Loudness drives approximate mouth movement. **You set the lyric timings and choreography.** Swapping the track keeps the existing camera cuts and 1,038-frame timeline.

## Scene guide

[![Four frames from the silent demo, from sunset to the final embrace](preview.jpg)](preview.jpg)

| Start | Shot | What to experiment with |
| --- | --- | --- |
| 00:00 | Sunset arrival | Change the tilt and distance of the opening camera move. |
| 00:08.88 | Overhead orbit | Adjust the rotation to reveal the courtyard pattern. |
| 00:17.44 | Lantern gallery | Change the stride and camera height during the run. |
| 00:31.16 | Reunion | Adjust the embrace and final pullback. |

<details>
<summary><strong>Where to edit the animation</strong></summary>

| File | Controls |
| --- | --- |
| [film.py](film.py) | The cast, wardrobe, sets and animation. Find `cuts` for shot boundaries, `frame()` for movement and `path()` for the feather. |
| [captions.json](captions.json) | Two-line sample captions. In `film.py`, `letters()` shapes the glyphs and `title()` animates the blocks. |
| [raster.cpp](raster.cpp) | Triangle drawing, depth and lighting. Run `make raster.so` after editing it. |
| [render.py](render.py) | Caption validation, audio analysis, preview sheets and MP4 export. |
| [test_render.py](test_render.py) | Run `make test` to check cue validation, all 12 shot openings and the final fade. |

</details>

## Roadmap

These ideas are open for [discussion and contributions](CONTRIBUTING.md).

- Import timed lyrics from SRT files.
- Let creators change the scene duration without editing Python.
- Add interchangeable character outfits and a second set.

## Troubleshooting

<details>
<summary><strong>Hindi letters look disconnected or RAQM is missing</strong></summary>

Check the active Python environment with `python -c "from PIL import features; print(features.check('raqm'))"`. The result should be `True`. If it is false, install a Pillow wheel with RAQM support in your virtual environment.

</details>

<details>
<summary><strong>The renderer cannot find raster.so</strong></summary>

Run `make raster.so` from the repository root. Run the Python commands from that same directory so the renderer can also find the bundled font.

</details>

<details>
<summary><strong>An output file already exists</strong></summary>

The renderer protects previous exports. Choose a fresh filename, such as `python render.py --output output/take-02.mp4`. For stills, use `python render.py --sheet --output output/take-02.jpg`.

</details>

---

Original code is available under the [MIT license](LICENSE). Project maintained by [Insideofcub](https://github.com/Insideofcub). The repository includes no game assets, film footage or commercial soundtrack. [Noto Sans Devanagari Bold license](FONT-LICENSE).

Independent project, unaffiliated with Mojang or Microsoft.
