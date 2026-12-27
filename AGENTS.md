# Working in Blender.MCP

This repository contains editable Blender projects, rendered media, and the Python scripts used to make them. Read [ROADMAP.md](ROADMAP.md) for the scene brief, the scene's `README.md` for its deliverables, and [scripts/README.md](scripts/README.md) for the commands that apply to it.

## 1. Start from the roadmap

- Build the scene the user names. If they ask for the next scene, take the first open idea in [ROADMAP.md](ROADMAP.md). Read the full brief before deciding what the still should show and what, if anything, should move in the animation.
- Work on one scene at a time. Finish its build, renders, documentation, and verification, then present the result and wait for the user's explicit approval before starting the next scene. Resolve any requested changes to the current scene before moving on.


## 2. Build an editable scene and keep its scripts

- Set `scene.cycles.device = "GPU"` during the build for every scene using Cycles, including builds on CPU-only hosts. Use `configure_cycles(scene)` from `scripts/scene_tools.py` when its denoising settings fit the scene. Verify GPU Compute in the saved project before any render-time device override. Leave other render engines unchanged.
- Always prefer headless Blender 5.2 LTS in Docker for scene builds and rebuilds. Run `.\build.ps1 <scene-slug>` from the repository root. If Docker is unavailable or the scene requires a different Blender version, use the documented fallback and explain why.
- Keep each scene's `.blend`, PNG still, and short `README.md` in `scenes/<scene-slug>/`. Include an MP4 when the scene calls for animation.
- Save the Python used to build and animate the scene in `scripts/<scene-slug>/`, including scene-building code run through MCP. Use `build_scene.py` as the build entry point. Reuse the existing scene primitives, renderer, and verifier where they fit. Preserve the entry points used by older scenes.
- Use English for repository documentation, scene folder names, and filenames. Use matching lowercase, hyphenated folder names under `scenes/` and `scripts/`. Keep the established names of existing files unless the task calls for a rename.
- Use Blender MCP for live inspection and edits when the task calls for it and the add-on is connected. Check which scene is active before editing, and preserve the user's unsaved work. Use Blender's background CLI for reproducible builds and renders. If a live session is unavailable and the CLI can produce the requested deliverable, use it and report that choice.

## 3. Render and verify the deliverables

- Run the scene's documented commands from the repository root with Blender 5.2. For a rebuild, use the documented `-generated.blend` path or another fresh output path. `BLENDER_SCENE_OUTPUT` applies to builders using `scripts/scene_tools.py`. Use the scene's own documented variable when it has one.
- Render the PNG and any MP4 from the saved `.blend`. If a camera, light, or animation changes, finish saving the revised project before rerendering the affected outputs. For a revised animated shot, compare the still against the same frame from the final MP4 to catch a render from an earlier project version.
- Open the saved project in Blender and run the documented verifier where available. Inspect the still and sample frames from the actual video to check the composition and motion against the brief. Check image dimensions and the video's frame count and frame rate. Report any checks that could not be run.
- Keep test renders, duplicate Blender files, `.blend1` backups, and thumbnail caches out of scene deliverables. If Git reports `Permission denied` on an MP4 in Windows, verify that the file is readable and inherits the destination folder's permissions. The shared renderer creates its final output in that folder to inherit its permissions.

## 4. Document and close out the scene

- Include a “Build with Docker” section in each scene README. Link to the relevant setup section in `docker/README.md`, give the scene-specific command to run from the repository root and name the generated Blender file. Check the required Blender version before recommending `build.ps1`.
- Keep “Render the source” and “Post-processing” in separate sections after the build instructions. Show the scene-specific commands, input and export paths, and how to process existing media without rebuilding. Use `postprocess.ps1` for films and the Docker FFmpeg service for individual stills.

- Give each scene a short English README with a description, links to its Blender project, still, video if present, and scripts. Embed the rendered still with descriptive alt text using `<img src="scene.png" alt="Description of the rendered scene" width="320">`. Keep preview widths at or below 320 pixels.
- Record the measured build and render times separately. Include the Blender version, render dimensions, and, for video, the frame count or duration and render device where relevant. State whether design and scripting time was tracked.
- Once the files are verified, add the scene links to the root README and update the script guide. Check the relative links and the diff, then present the scene for approval with links to the deliverables and any remaining issues. After approval, mark the idea complete in the roadmap and preserve the original brief.
