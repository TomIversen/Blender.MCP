# Scene scripts

Each scene uses matching folders under [`scripts/`](.) and [`scenes/`](../scenes/). Run the commands below from the repository root with Blender 5.2.

## Cabin in a Snow Globe

- [`build_scene.py`](snow-globe/build_scene.py) builds and saves an editable Blender project.
- [`animate_scene.py`](snow-globe/animate_scene.py) adds the camera orbit and falling snow. The build script runs it automatically.
- [`render_video.py`](snow-globe/render_video.py) renders the animation to MP4. Add `--device CUDA` to use a compatible NVIDIA GPU.
- [`verify_scene.py`](snow-globe/verify_scene.py) checks the camera orbit, snowfall, and loop. It can also validate an MP4 or render three additional views with `--angles <folder>`.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/snow-globe/build_scene.py
blender -b "scenes/snow-globe/snow-globe-cabin-generated.blend" --python-exit-code 1 --python scripts/snow-globe/render_video.py -- "scenes/snow-globe/snow-globe-cabin-generated.mp4"
blender -b "scenes/snow-globe/snow-globe-cabin-generated.blend" --python-exit-code 1 --python scripts/snow-globe/verify_scene.py -- --video "scenes/snow-globe/snow-globe-cabin-generated.mp4"
```

Set `SNOW_GLOBE_OUTPUT` to choose a different Blender file path, or set `SNOW_GLOBE_RENDER=1` to save a still PNG alongside it. Existing outputs are protected from overwrite.

## Matchbox Café

[`build_scene.py`](matchbox-cafe/build_scene.py) builds the matchbox, café furniture, signage, and lighting, then saves an editable Blender project.

```powershell
$env:MATCHBOX_RENDER = '1'
blender -b --factory-startup --python-exit-code 1 --python scripts/matchbox-cafe/build_scene.py
```

The script writes `matchbox-cafe-generated.blend` and, with rendering enabled, `matchbox-cafe-generated.png` in [`scenes/matchbox-cafe/`](../scenes/matchbox-cafe/). Set `MATCHBOX_OUTPUT` to select a different Blender file path.
