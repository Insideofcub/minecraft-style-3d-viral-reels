# Minecraft Style 3D Viral Reels

Render a **34.6-second vertical animation** on a CPU. A golden feather leads two characters through a palace courtyard at dusk. The camera follows their hands, rises above a patterned floor and tracks them through a lantern gallery.

![Four frames showing the sunset, overhead courtyard, lantern gallery and reunion](preview.jpg)

The V2 scene has 12 camera sections, animated Hindi lettering, articulated elbows, eye and brow movement, projected shadows and a moving light. Python animates the scene. A C++ software rasterizer draws the geometry and FFmpeg encodes **720 × 1280 H.264 at 30 fps**.

## Try it on Linux

Use Python 3.10 or later, a C++17 compiler, Make and FFmpeg with libx264. On Ubuntu or Debian, run these commands from the repository root.

```bash
sudo apt install g++ make ffmpeg python3-venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
make preview
make demo
```

Open `output/preview.jpg` for four sample frames or `output/reel.mp4` for the silent demo. The renderer checks for RAQM in Pillow so Devanagari characters join correctly. It stops if the output path already exists. Pick a different filename for another render.

## Add your own song and text

Put your own music or video in the ignored `local/` directory. Copy `captions.json` there and edit the copy.

```bash
mkdir -p local
cp captions.json local/words.json
# Place your licensed audio at local/song.m4a
python render.py --audio local/song.m4a --captions local/words.json --output output/duet.mp4
```

Each JSON row gives the first line's start time, second line's start time, first line and second line. Times are absolute seconds. Start at zero and use increasing cue times. Set the second time to zero when the second line is empty.

```json
[
  [0, 0.85, "नीला अंबर", "सुनहरी शाम"],
  [3.2, 0, "साथ", ""]
]
```

The scene always runs for 1,038 frames. The audio is trimmed or padded with silence and encoded to AAC. Loudness drives approximate mouth movement. The captions and choreography are manually timed. Changing the audio alone keeps the existing words and camera timing.

## Edit and test

- Change the cast, wardrobe, set geometry, feather path and camera cuts in `film.py`.
- Change lighting and triangle drawing in `raster.cpp`, then rebuild with `make raster.so`.
- Use `python render.py --frames 90 --output output/first-three-seconds.mp4` for a quick animation test.
- Run `make test` to check cue validation, all 12 shot openings and the final fade.

The project contains original voxel models and sample captions. It includes no game assets, movie footage or commercial soundtrack. See [FONT-LICENSE](FONT-LICENSE) for Noto Sans Devanagari Bold. This is an independent project unaffiliated with Mojang or Microsoft.
