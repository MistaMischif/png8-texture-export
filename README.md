# PNG-8 Texture Export

**A Thanksgiving gift to fellow game creators from COLTRAN Studios.**

Select PNG textures, choose where they go, and press **Go**. A small local tool
for the repetitive export work that gets between an idea and a playable game.

## Download and run

**[Download for Windows x64](https://github.com/MistaMischif/png8-texture-export/releases/download/v1.4.0/PNG8-Texture-Export-1.4.0-Windows-x64.zip)** · [All release files](https://github.com/MistaMischif/png8-texture-export/releases/tag/v1.4.0) · [Source](https://github.com/MistaMischif/png8-texture-export)

Download the Windows x64 ZIP from this repository's Releases page, extract it,
and double-click **PNG8-Texture-Export.exe**. Keep the accompanying `_internal`
folder beside the executable. No Python installation, account, subscription,
Photoshop, or internet connection is required to use the Windows build.

1. Click **Select PNG files…** and select one or more textures.
2. The output folder starts at the source folder. Change it to save copies
   elsewhere, or check **Overwrite original files** to replace the selected files.
3. Press **Go**. Results appear in the window, with a JSON report in the output
   folder (or beside the first selected file when overwriting).

Overwrite mode replaces originals directly, without backups or duplicate originals.
In separate-output mode, existing destination files are reported rather than replaced.
When selecting files from several folders, the first file's folder supplies the
default destination; overwrite mode always writes each file back to its own location.

## What it does

- Writes indexed PNG-8: an 8-bit palette index and up to 256 palette entries.
- Preserves dimensions and checks every pixel's alpha value after saving.
- Removes ICC profiles, sRGB/gamma information, EXIF, text, DPI, and other metadata.
- Keeps the transparency data needed to display the image.
- Processes selected files locally; no uploads, analytics, or background services.

Images with more than 256 RGBA colors require color reduction. Their colors can
change; the report records that change. Alpha stays exact. This is not Photoshop's
palette algorithm, and PNG-8 is not the same as RGB with 8 bits per channel.
Animated PNG is not supported. White pixels already opaque in the input remain
opaque; the tool does not guess which pixels should be transparent.

## Built from a real development task

This utility grew from the texture-export workflow for the **Cradle to the Grave**
port in Meta Horizon Studio. It turns repeated manual exports into a local batch
process. It is an independent COLTRAN Studios tool, not an official Meta or Adobe
product. PNG structure and alpha preservation are tested; rendering in every game
engine is not guaranteed.

## COLTRAN Studios

We build games and the tools that help bring them to life. This release shares
a practical piece of our development process with other creators.

**Less repetitive exporting. More time building your game.**

## Donate / support COLTRAN Studios

Enjoy the tool? Donations can help support the games and practical tools we build.
Supporting the studio is optional: the entire app stays free, with no signup
and no paid feature unlocks.

Open the **Donate** tab in the app to see available support options. Payment
accounts are not connected yet, so donations are not currently being accepted.
You can also support the project by sharing it, starring the repository, or
reporting a reproducible bug.

Payment links can be added to `donations.json` without rebuilding the app.
See [donation setup](SUPPORT_SETUP.md).

## Free to use, free to share

Released under the MIT license. You may use, modify, and redistribute the tool,
including commercially, while retaining the copyright and license notice.
The Donate tab is optional and never unlocks features. Payment links are not
configured in this initial package; no payments can be taken through it yet.
See `SUPPORT_SETUP.md` to add owner-supplied donation links without rebuilding.

## Run from source

Python 3.11+ with Tk is required. Install the pinned dependency and start the app:

```sh
python -m pip install -r requirements.txt
python app.py
```

Command-line use:

```sh
python png8.py texture.png --output converted
python png8.py texture.png --overwrite-originals
```

Run the tests with `python -m unittest test_png8.py`. Windows is the tested
distribution platform; source portability to other operating systems is unverified.
See `BUILD.md` for packaging and `VERIFICATION.md` for release evidence.
