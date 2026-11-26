# Release verification — 1.4.0

Test environment: Windows x64, Python 3.11.9, Pillow 12.2.0, PyInstaller 6.17.0.

- Nine conversion tests passed: full 256-level alpha preservation, color
  quantization without a rejection cutoff, same-file overwrite without backups,
  repeated overwrite, protected separate outputs, duplicate filename handling,
  corrupt inputs, animated PNG rejection, and files from multiple folders.
- Hidden GUI smoke tests passed: Go invokes the worker, writes output, displays
  completion, and restores controls. Source-folder defaults and manually chosen
  output-folder retention passed.
- Bundled Windows executable smoke test checks Tk startup, the GUI worker,
  indexed PNG-8 output, exact RGBA for a synthetic 256-color image, metadata
  removal, and overwrite with no duplicate original or backup directory.
- Development testing converted five selected Cradle to the Grave textures and
  verified their saved alpha channels. These private game assets are not included.

The founder has tested the local tool during development. This packaged binary
has not been tested on a second clean PC. It is unsigned. Donation checkout is
not tested because no payment destination has been configured. Engine rendering
compatibility is not established by these PNG and application checks.
