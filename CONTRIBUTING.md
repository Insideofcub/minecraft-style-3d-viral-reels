# Contributing

Start with the [Linux setup](README.md#quick-start). Fork the repository and create a branch for one change.

## Check your work

Run these commands from the repository root in your activated Python environment.

```bash
make test
python render.py --sheet --output output/review.jpg
python render.py --frames 90 --output output/motion-check.mp4
```

Choose fresh filenames if you have already run the checks. For a change to a later shot, render the full sequence and inspect the affected timestamps. Check that Hindi vowel marks stay connected, the text clears the faces, and cuts leave enough time to read each phrase.

## Open a pull request

Describe what changed, how you tested it and which timestamps to inspect. For a visual change, attach a small before-and-after image using the sample captions. For a rendering optimization, include the CPU, frame count and elapsed time.

Keep personal recordings, commercial songs, movie clips, credentials and generated binaries out of commits. Use original or appropriately licensed material and document any attribution. Original code contributions are covered by the [MIT license](LICENSE). The bundled font has [separate terms](FONT-LICENSE).

## Report a bug

Include the command, error, operating system, Python and FFmpeg versions, and a minimal example using sample text. If the issue concerns a specific frame, include its timestamp. Remove private paths and tokens before sharing logs.
