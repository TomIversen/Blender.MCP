# Headless Blender in WSL2

The PowerShell commands use Docker Engine in the `Ubuntu-24.04` WSL2 distribution. Blender 5.2 LTS runs in a temporary Linux container. You can leave the desktop application closed. The interactive MCP tools still need a running Blender session.

## Run a scene

From the repository root in PowerShell, run these commands in order.

```powershell
.\build.ps1 winter-rally
.\render.ps1 winter-rally
.\verify.ps1 winter-rally
```

The build saves a fresh editable project. The renderer opens that project and writes a PNG at its saved frame. If the timeline contains multiple frames, it also renders an H.264 MP4 at half the still resolution. Verification reopens the project and checks the camera, dimensions, frame count and frame rate. Winter Rally also runs its race and wheel checks.

| Windows file under `D:\Repos\Blender.MCP\scenes\winter-rally\` | Contents |
| --- | --- |
| `winter-rally-generated.blend` | Editable project |
| `winter-rally-generated.png` | Still |
| `winter-rally-generated.mp4` | Animation |

Compose mounts the repository at `/workspace` with write access under `/workspace/scenes`. Removing a container leaves the files on Windows. Existing outputs block a new run. Move the generated files together before rebuilding. Git ignores these working copies. Review them before replacing published files.

For a quick still, or to finish the video separately, use these commands after building.

```powershell
.\render.ps1 winter-rally -Format Still
.\verify.ps1 winter-rally -Format Still
.\render.ps1 winter-rally -Format Video
.\verify.ps1 winter-rally
```

Rendering defaults to CUDA. Use `-Device CPU` on the render command to run without an NVIDIA GPU. The build and verification containers run without GPU access. They may log a CUDA library warning when Blender checks available devices.

## PNG sequences and post-processing

Build the separate FFmpeg image once on a fresh host with `wsl.exe -d Ubuntu-24.04 -- docker compose build post`. This service reads scenes through a read-only mount. It needs no GPU. Run the following from the repository root.

### Grade an existing MP4

```powershell
.\postprocess.ps1 bookshelf-to-harbour-rally -Profile Miniature
.\postprocess.ps1 bookshelf-to-harbour-rally -Profile Vintage
.\postprocess.ps1 bookshelf-to-harbour-rally -Profile HomeMovie
```

The default source is the published MP4. Use `-Source Generated` for the local `-generated.mp4` instead. FFmpeg decodes the film once to numbered RGB PNGs. Additional profiles reuse the same PNGs. The 3D scene stays closed. Decoding preserves the detail available in the compressed movie. Each new MP4 is a lossy H.264 encode.

Exports go to `renders/<scene>/<source-stem>-<profile>.mp4` on Windows. The folder is ignored by Git. Move an existing export before repeating that profile. The script checks resolution, frame rate, frame count and audio stream count and decodes the output before publishing it. Use constant-frame-rate SDR MP4s with even dimensions. Existing MP4 audio tracks are copied.

| Profile | Treatment |
| --- | --- |
| Miniature (default) | Warm highlights, cooler shadows, slightly richer colours, soft highlight glow, mild vignette and animated grain |
| Cinematic | Added contrast, split tones, vignette and light grain |
| HomeMovie | Warm, faded colour, softened detail, subtle gate weave and exposure drift, vignette and animated grain |
| Winter | Cooler shadows, warm highlights and fine grain |
| Vintage | Muted colour, faded contrast, warm tint, stronger vignette and grain |
| Clean | No creative filters |

The `HomeMovie` profile produces a `-homemovie.mp4` file. The filter enlarges the image by 12 pixels horizontally and 8 vertically, then moves a crop the size of the original frame. This leaves a little less room at the edges. Frame timing and audio stay unchanged.

### Highlight lights with FogGlow and Streaks

Use either switch or both with any profile and source. Choose `Clean` to isolate the lighting effects. Omitting the switches preserves the original profile, including Miniature's built-in glow.

```powershell
.\postprocess.ps1 christmas-tree-frozen-lake -Profile Clean -FogGlow
.\postprocess.ps1 christmas-tree-frozen-lake -Profile Clean -Streaks
.\postprocess.ps1 christmas-tree-frozen-lake -Profile HomeMovie -FogGlow -Streaks
```

FogGlow spreads highlights into soft halos at two radii. Streaks adds horizontal and vertical rays. FFmpeg builds both from bright RGB channels before applying the profile. Snow, reflections and bright paint can also pick up the effect. These filters approximate optical glare in the PNG sequence. They have no access to Blender's light sources or HDR values.

Output names include the selected switches in a fixed order, for example `christmas-tree-frozen-lake-homemovie-fogglow-streaks.mp4`.

### Compare light strengths

Each crop shows the same lights on [the frozen lake](../scenes/christmas-tree-frozen-lake/README.md) at frame 85 (3.5 seconds) with the `Clean` profile. Look at the blue bulb on the bottom right. Streaks draws a cross through it. FogGlow spreads the light in a soft circle.

| Strength | Streaks only | FogGlow only |
| --- | --- | --- |
| 0 | <img src="examples/streaks-0.png" width="256" alt="Streaks at 0 on the tree lights"> | <img src="examples/streaks-0.png" width="256" alt="FogGlow at 0 on the tree lights"> |
| 25 | <img src="examples/streaks-25.png" width="256" alt="Streaks at 25 on the tree lights"> | <img src="examples/fogglow-25.png" width="256" alt="FogGlow at 25 on the tree lights"> |
| 50 | <img src="examples/streaks-50.png" width="256" alt="Streaks at 50 on the tree lights"> | <img src="examples/fogglow-50.png" width="256" alt="FogGlow at 50 on the tree lights"> |
| 75 | <img src="examples/streaks-75.png" width="256" alt="Streaks at 75 on the tree lights"> | <img src="examples/fogglow-75.png" width="256" alt="FogGlow at 75 on the tree lights"> |
| 100 | <img src="examples/streaks-100.png" width="256" alt="Streaks at 100 on the tree lights"> | <img src="examples/fogglow-100.png" width="256" alt="FogGlow at 100 on the tree lights"> |

Start at **25** for a subtle effect. **50** matches the original `-Streaks` and `-FogGlow` switches. At **75–100**, check bright surfaces such as the snow for unwanted flare. Each strength takes an integer from 0 to 100 and overrides its switch. Zero disables that effect.

Preview one frame before exporting the film. The first run may decode the source into the PNG cache. Frame numbers start at 1. Previews use the full image. The table crops the centre of the tree to make comparison easier.

```powershell
.\postprocess.ps1 christmas-tree-frozen-lake -Profile Clean -StreaksStrength 75 -PreviewFrame 85
.\postprocess.ps1 christmas-tree-frozen-lake -Profile Clean -FogGlowStrength 35 -StreaksStrength 75 -PreviewFrame 85
```

Remove `-PreviewFrame 85` to export the whole movie. Previews are saved under `renders/<scene>/`. Move a previous preview before repeating the same settings. Animated grain can vary between a preview and the encoded film.


### Render PNGs directly from Blender

```powershell
.\build.ps1 winter-rally
.\render.ps1 winter-rally -Format Frames
.\postprocess.ps1 winter-rally -Source Frames -Profile Winter
```

If a generated project already exists, skip the build. After an interruption use `.\render.ps1 winter-rally -Format Frames -Resume`. Blender skips valid PNGs, renders missing or damaged frames and publishes each completed image by renaming a temporary file. This path uses the shared video settings of half resolution and eight Cycles samples, with 8-bit RGB PNGs. It creates silent movies named `<stem>-generated-frames-<profile>.mp4`. The original direct MP4 workflow remains available with `-Format Video`.

### Storage and testing

#### Find the PNG files

| Content | Location |
| --- | --- |
| Projects, stills and published films | `D:\Repos\Blender.MCP\scenes\<scene>\` |
| Post-processed movies and previews | `D:\Repos\Blender.MCP\renders\<scene>\` |
| PNGs rendered with `-Format Frames` | `/frames/<scene>/blend/<SHA-256>/` |
| PNGs decoded from an MP4 | `/frames/<scene>/mp4/<SHA-256>/` |

Both container paths use the persistent Compose volume `frames`. In this checkout its Docker name is `blendermcp_frames`. On Ubuntu-24.04 in WSL2 the mount point is `/var/lib/docker/volumes/blendermcp_frames/_data/`. Docker may restrict direct access. Check the actual path if you change the Compose project name or Docker data directory.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker volume inspect blendermcp_frames --format "{{.Mountpoint}}"
```

Each source file has a directory named after its full SHA-256 digest. Inside are `sequence.json`, a lock file and numbered images starting with `000001.png`. For example, a 384-frame Winter Rally render ends at `000384.png`. Stopping a container or updating Blender leaves the volume intact. Use packed assets and keep the same Blender version and device when resuming. Changes to external assets alone do not change the digest.

#### Inspect disk use

Run [frames.ps1](../frames.ps1) from the repository root with the [post image](#install-or-rebuild-the-image) installed. The commands read the cache through Docker without copying images to Windows.

```powershell
.\frames.ps1 -List
.\frames.ps1 -Usage
.\frames.ps1 -List -Scene winter-rally -Source Blend
.\frames.ps1 -Usage -Source MP4
```

The list shows the first 12 hash characters, numbered PNG count versus expected count, size and lock state. Counts do not check image integrity. Usage totals PNG bytes by scene and source, including temporary frames. For directory usage including metadata, run `wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint du post -h --max-depth=3 /frames`.

#### Clean up selected sequences

Start with a preview. Removing decoded MP4 frames costs another decode on the next run. Removing Blender frames costs a new 3D render. Use `-Hash` with a unique prefix of 8 to 64 characters from the list to target one version.

```powershell
.\frames.ps1 -Clean -Scene winter-rally -Source MP4 -WhatIf
.\frames.ps1 -Clean -Scene winter-rally -Source Blend -Hash 740769253469 -WhatIf
.\frames.ps1 -Clean -Scene winter-rally -WhatIf
.\frames.ps1 -Clean -All -WhatIf
```

Remove `-WhatIf` to request deletion. PowerShell asks for confirmation by default. Without `-Source`, both kinds are selected. Active sequences are skipped. If the selected files change between preview and confirmation, the script cancels the deletion. It leaves metadata and locks in place and never cleans Windows folders. Empty caches disappear from the list. Avoid deleting the Docker volume, which would remove every sequence.

To discard decoded PNGs right after a successful MP4-based export, add `-DiscardFrames` to `postprocess.ps1`. This option leaves Blender-rendered frames alone.

Test the [cleanup helper](frames.py) on disposable files with `wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post docker/test_frames.py`.

The [profile definitions](postprocess.py) are shared by both paths. Test all profiles, audio and recovery with `wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T --entrypoint python3 post docker/test_postprocess.py`.

## Install or rebuild the image

The configured host uses Docker Engine with Compose and NVIDIA Container Toolkit inside Ubuntu. From the Windows repository root, check the engine and build the local image once.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker version
wsl.exe -d Ubuntu-24.04 -- docker compose version
wsl.exe -d Ubuntu-24.04 -- docker compose build blender post
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender --version
```

The [Dockerfile](Dockerfile) verifies the Linux x64 archive against the checksum pinned in Compose. Both services use the same image. Changes to scene scripts are available on the next run. Rebuild the image when changing Blender or its Linux dependencies. Runtime containers have no network access.

## Update Blender 5.2 LTS

Run these commands individually from PowerShell. Without a flag the script checks for updates.

| Command | Effect |
| --- | --- |
| `.\update-blender.ps1 -Check` | Compare the Compose pin with the latest stable Linux x64 patch in the [5.2 directory](https://download.blender.org/release/Blender5.2/). |
| `.\update-blender.ps1 -Update` | Build the latest 5.2.x image and activate it after testing. An up-to-date installation skips the build. |
| `.\update-blender.ps1 -Rollback` | Test and restore the previous local image without downloading anything. |

The [PowerShell script](../update-blender.ps1) runs [the updater](update.py) with Python 3 and curl in Ubuntu. Docker checks the archive against Blender's SHA-256 manifest. A temporary container opens the published Winter Rally project, checks the race, confirms the Blender version and renders a 640 × 360 still using CUDA. The repository is read-only during this test.

A failed build or test leaves the active configuration unchanged. Successful activation replaces [docker-compose.yml](../docker-compose.yml) and records the previous version and checksum in `x-previous`. Keep the previous image locally for rollback. Both Compose services share one active version. Existing containers finish on their original image. Commit the updated Compose file to share the pin. Desktop Blender is managed separately.

Run offline regression tests with `wsl.exe -d Ubuntu-24.04 -- python3 -B docker/test_update.py`.

## Scope

Run `.\build.ps1 <scene-slug>` with the scene folder name for any scene in this repository. All builders support the Blender 5.2 LTS image. The [MCP test](../scenes/blender-531-mcp-test/README.md) also has a separate live check that uses desktop Blender 5.3.1.

The shared renderer handles standard stills and movies. See the [scene commands](../scripts/README.md) for custom exports, audio, alternate views and additional checks. For a custom Blender command, run Compose from the repository root. The image already supplies background mode, factory startup and a nonzero exit code for Python errors.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/winter-rally/winter-rally.blend --python scripts/winter-rally/check_race.py
```
