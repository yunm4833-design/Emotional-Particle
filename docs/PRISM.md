# Emotional Particle 0.7 artwork

## Runtime

The plugin links eight 1600 × 640 Cycles JPEGs and Outfit Medium into its JUCE binary. Blender is only needed to regenerate the optical layers. No external art folder, network connection or graphics driver extension is required.

The UI thread decodes each mood on first use and feathers the edges. Open editors share the cache within their process. Eight decoded ARGB layers take about 31.25 MiB. The last editor releases the cache. Switching moods blends both the optical layers and their corresponding wave paths.

The refracted glass, decorative dust and light strands are baked into each scene. The JUCE layer draws the scope from recent input, animates the central flare and orbit, and tracks live DSP voices from the lock-free telemetry queue. Silence leaves a dim scene. Decorative particles do not count toward the active grain total. The timer targets 60 Hz and actual frame rate depends on the host.

## Regenerate one layer

Use Blender 4.3.2 in a dedicated background process from the repository root. Choose a separate output folder to review the result before replacing a bundled file.

```sh
mkdir -p build-art
blender -b --factory-startup --python-exit-code 1 -P scripts/prism.py -- Dreamy build-art
```

The script accepts the exact base name of any JPEG under `Assets/Prism`. The internal order of the Blender script matches the buttons. JUCE maps filenames to the host's original program indices independently to preserve automation.

The 1920 × 1080 camera is cropped to x = 160…1760 and y = 140…780. The core is at (960, 365). Changes to these coordinates or the curve functions should be mirrored in `Source/Visual/GranularVisualizer.cpp`. Compare the editor at 50%, 75% and 125% with AU details open and closed.

The `ep_preview` build target writes a PNG for each mood, checks live input brightening and replays fast mood changes. The macOS CI job also sends native mouse events to the installed Audio Unit in a Cocoa window.
