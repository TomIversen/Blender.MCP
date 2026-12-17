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

## Install or rebuild the image

The configured host uses Docker Engine with Compose and NVIDIA Container Toolkit inside Ubuntu. From the Windows repository root, check the engine and build the local image once.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker version
wsl.exe -d Ubuntu-24.04 -- docker compose version
wsl.exe -d Ubuntu-24.04 -- docker compose build blender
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

Use the scene folder name as the argument. These commands target Blender 5.2 projects using the shared renderer. Older builders keep their own filenames and may require extra steps for audio, separate animation scripts, custom checks or alternate views. See the [scene commands](../scripts/README.md) for those exports and for projects that require Blender 5.3.1.

For a custom Blender command, run Compose from the repository root. The image already supplies background mode, factory startup and a nonzero exit code for Python errors.

```powershell
wsl.exe -d Ubuntu-24.04 -- docker compose run --rm -T blender scenes/winter-rally/winter-rally.blend --python scripts/winter-rally/check_race.py
```
