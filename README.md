# Emotional Particle

[简体中文](README-中文.md) · [0.7.0 preview builds](https://github.com/yunm4833-design/Emotional-Particle/actions/runs/50477022116) · [0.6.3 release](https://github.com/yunm4833-design/Emotional-Particle/releases/tag/v0.6.3-rc1)

Turn a bass line into a sequence of glitch fragments, stretch a chord into a drifting cloud, or freeze a single note and scatter it across the stereo field. **Emotional Particle** is a granular audio effect for **macOS (AU and VST3)** and **Windows (VST3)**.

![Emotional Particle 0.7.0 playing the Dreamy preset, Floating Memories](docs/preview.png)

*Dreamy · Floating Memories — captured from the 0.7.0 JUCE editor on macOS.*

**Version guide** · The screenshots show the [0.7.0 development branch](https://github.com/yunm4833-design/Emotional-Particle/tree/feature/prism-moods). The main branch and the 0.6.3 release retain the earlier interface.

## Play the effect

1. Insert the effect on an audio track. Start with **Anxious** for chopped bass or **Dreamy** for a wide, shimmering texture.
2. Turn **Intensity** to change how much the grains vary. Open **Sound Details** and use **Mix** to set the wet signal independently. At 0%, only the dry signal passes through the output trim.
3. Engage **Freeze** to stop writing to the four-second stereo buffer. Explore the captured sound with **Position**, **Pitch** and **Reverse**. Render the track to keep a frozen passage, since the audio buffer is not saved in the project.

The engine supports 128 simultaneous grains and morphs between moods over 800 ms. Four controls flank the display. Sound Details reveals eight more, including width, tone, motion and drive.

## Eight moods

The 0.7.0 editor combines embedded Blender Cycles renders with a live waveform and individual grain lights. Attacks brighten the central orb. Grain position follows pan, read offset and pitch, while brightness follows the envelope. Blender is only needed to [rebuild the artwork](https://github.com/yunm4833-design/Emotional-Particle/blob/feature/prism-moods/docs/PRISM.md).

| **Melancholic**<br>[![Melancholic](docs/moods/Melancholic.png)](docs/moods/Melancholic.png) | **Dreamy**<br>[![Dreamy](docs/moods/Dreamy.png)](docs/moods/Dreamy.png) |
| :---: | :---: |
| **Calm**<br>[![Calm](docs/moods/Calm.png)](docs/moods/Calm.png) | **Anxious**<br>[![Anxious](docs/moods/Anxious.png)](docs/moods/Anxious.png) |
| **Nostalgic**<br>[![Nostalgic](docs/moods/Nostalgic.png)](docs/moods/Nostalgic.png) | **Hopeful**<br>[![Hopeful](docs/moods/Hopeful.png)](docs/moods/Hopeful.png) |
| **Lonely**<br>[![Lonely](docs/moods/Lonely.png)](docs/moods/Lonely.png) | **Furious**<br>[![Furious](docs/moods/Furious.png)](docs/moods/Furious.png) |

<details>
<summary>Sound Details in the AU and expanded editors</summary>

The AU panel opens inside the existing window. Use either Sound Details button to toggle it.

![AU controls in a fixed-height window](docs/preview-au-details.png)

![Expanded editor with all twelve controls](docs/preview-details.png)

</details>

Use the **− / +** buttons to scale the editor from 50% to 125%. The default is 75%. Each instance remembers its size. Hosts that support resizing also allow corner dragging.

## Download and install

For **0.7.0**, open the [validated build](https://github.com/yunm4833-design/Emotional-Particle/actions/runs/50477022116) and scroll to **Artifacts**. Choose `EmotionalParticle-macOS` or `EmotionalParticle-Windows`, then unpack the ZIP inside. GitHub may require sign-in and artifacts expire. [Versioned releases](https://github.com/yunm4833-design/Emotional-Particle/releases) are listed separately.

Close the host and back up your existing bundle before installing. Both versions use the same plug-in IDs and filenames.

| Host platform | Bundle | Destination |
| --- | --- | --- |
| macOS 11+ · Apple Silicon and Intel | AU · `.component` for Logic Pro | `~/Library/Audio/Plug-Ins/Components/` |
| macOS 11+ · Apple Silicon and Intel | VST3 · `.vst3` | `~/Library/Audio/Plug-Ins/VST3/` |
| Windows 10/11 · x64 | VST3 · complete `.vst3` folder | `C:\Program Files\Common Files\VST3` |

Reopen the host and rescan if needed. The Mac builds use ad hoc signing and have no Apple notarization. See [macOS signing](docs/MAC-SIGNING.md). AAX requires a separate licensed SDK and PACE signing. Public packages include only the formats above.

Projects from before 0.6 migrate their saved Mix offset to an absolute wet percentage. Check existing Mix automation because its normalized values now control the wet percentage directly.

## Build

CMake 3.22+, C++17. JUCE 7.0.12 is fetched at an exact commit; legacy compiler compatibility changes and a macOS SDK window-snapshot compatibility change are applied by `cmake/JuceCompatibility.cmake`. `-DJUCE_SOURCE_DIR=/path/to/JUCE` can use a local checkout of that version.

Windows: run `./build-windows.ps1` with Visual Studio 2022's C++ desktop workload installed.

macOS: run `./build-macos.sh` with Xcode and command-line tools installed. It builds both Apple Silicon and Intel slices. `auval -v aufx Empr Spor` validates an installed AU on the architecture running auval; universal slice presence is checked separately by CI.

Linux tests: install ALSA, FreeType and X11 development packages, then:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Debug -DEP_SANITIZE=ON
cmake --build build --parallel 2
xvfb-run -a ctest --test-dir build --output-on-failure
```

Optional AAX: see [docs/AAX.md](docs/AAX.md). CI does not contain or redistribute the Avid SDK.

## Stability and known limits

See [docs/STABILITY.md](docs/STABILITY.md). A user-supplied Live 12.4.16 dump identifies a Windows UI/heap failure; it is not evidence of an audio-thread crash, nor sufficient proof of the first corrupting operation. Regression tests and native MSVC builds reduce identified risks; a Live retest is still required before calling this issue resolved.

The visualizer targets 60 Hz and draws artistic amplitude-reactive motes in addition to actual grain nuclei. It is not an FFT. Cubic resampling is not bandlimited; high pitch/drive can alias. Freeze audio is not saved with presets. Only mono/mono and stereo/stereo buses are supported.

## License

Original code: MIT, see LICENSE. JUCE 7.0.12 uses GPLv3 or a suitable JUCE commercial license. Distributed combined binaries must comply with the chosen JUCE license; an MIT license for original code alone does not make JUCE binaries proprietary. The build fetches complete pinned JUCE source and documents local changes. Questrial (0.6.3) and Outfit (0.7.0) use the SIL Open Font License. Retain all third-party notices. Avid SDK/PACE terms are separate.
