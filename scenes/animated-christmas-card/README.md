# Animated Christmas Card

[Film](animated-christmas-card.mp4) · [4K still](animated-christmas-card.png) · [Gallery](gallery.html) · [Portrait](animated-christmas-card-portrait.mp4) · [Snow loop](animated-christmas-card-loop.mp4) · [Blender project](animated-christmas-card.blend) · [Video edit](animated-christmas-card-video-editing.blend)

<img src="animated-christmas-card.png" alt="The open card with a snowy Norwegian village, steam train, skaters and a gold Christmas greeting" width="320">

The cover lifts from a candlelit table and three ridges rise behind eight painted buildings. Windows light up across the village. Skaters circle the pond as a train passes the market. A sleigh crosses the moon before the camera returns to the greeting.

## Editing

The [compositor](../../scripts/animated-christmas-card/compositor.py) applies Fog Glow (Low, Size 0.8), then Bloom (Medium, Strength 0.167). The final Film Grain node uses Super 8 mm with Factor 0.4 and Animated enabled. Each frame gets a new grain pattern, including in the snow loop.

Select the Animated Christmas Card scene and go to frame 193 to see both lines at full size. The heading grows over frames 151-182 and the personal message over frames 166-193. Its separate Parchment.001 material has Emission Strength 1.000. The text stays on the card as the camera moves through the village. Preview the hero composition at frame 697 or play frames 1–720 at 24 fps. Edit the text objects **Inscription**, **Greeting** and **Personal message** to personalize the card. Camera 01 follows the action. Cameras 02–12 hold still compositions. Postcard master frames the four-second loop.

The [skating check](../../scripts/animated-christmas-card/verify_skaters.py) samples both paths every half frame. At full scale, a disc enclosing each skater clears the boards, rails and posts by at least 4.5 mm horizontally.

This is a stylized paper interpretation of the [brief](BRIEF.md). The folds use keyed hinges and compressed depth. The cover reaches vertical at frame 214, one frame before the rear ridge. The [fold check](../../scripts/animated-christmas-card/verify_folds.py) measured 4.3 mm minimum clearance from the decorated cover. Other paper layers can overlap during opening. Smoke is represented by paper beads. The train follows a short straight bridge without a tunnel, and several figures and shop interiors are simplified. The soundtrack is silent.

## Gallery

[Card](animated-christmas-card.png) · [Gold lettering](animated-christmas-card-02.png) · [Village](animated-christmas-card-03.png) · [Tree](animated-christmas-card-04.png) · [Train](animated-christmas-card-05.png) · [Pond](animated-christmas-card-06.png) · [Bakery](animated-christmas-card-07.png) · [Church](animated-christmas-card-08.png) · [Forest](animated-christmas-card-09.png) · [Moon](animated-christmas-card-10.png) · [Cocoa](animated-christmas-card-11.png) · [Greeting](animated-christmas-card-12.png)

## Production

Blender 5.3.1 rendered the scene using EEVEE on a Quadro RTX 4000. All videos use 24 fps. Build time measures a separate script rebuild including startup. The renders use the artist-edited project. Render times measure the individual Blender render calls. Design, scripting and live MCP time were untracked.

| Step | Output | Time |
| --- | --- | ---: |
| Build and save | Editable project | 2.66 s |
| Hero still | 3840 × 2160 | 6.72 s |
| Eleven camera stills | 1920 × 1080 each | 10.02 s |
| Main film | 1920 × 1080, 720 frames | 212.97 s |
| Snow loop | 1280 × 720, 96 frames | 24.64 s |
| Portrait | 720 × 1280, 720 frames | 130.56 s |

[Build](../../scripts/animated-christmas-card/build_scene.py) · [Village](../../scripts/animated-christmas-card/village.py) · [MCP](../../scripts/animated-christmas-card/show_live.py) · [Render](../../scripts/animated-christmas-card/render.py) · [Verify](../../scripts/animated-christmas-card/verify.py) · [Commands](../../scripts/README.md#animated-christmas-card)

## Build with Docker

Follow the [Docker setup guide](../../docker/README.md#install-or-rebuild-the-image) once. From the repository root, run this PowerShell command to build the scene in headless Blender 5.2.

```powershell
.\build.ps1 animated-christmas-card
```

Blender saves `scenes/animated-christmas-card/animated-christmas-card-generated.blend`. Move any previous `-generated` outputs before rebuilding.

## Render the source

Use the local Blender CLI with EEVEE for the main film. The [export guide](../../scripts/README.md#animated-christmas-card) covers the loop and portrait versions. Skip this step if you already have `scenes/animated-christmas-card/animated-christmas-card-generated.mp4`.

```powershell
blender -b scenes/animated-christmas-card/animated-christmas-card-generated.blend --python-exit-code 1 -P scripts/animated-christmas-card/render.py -- scenes/animated-christmas-card/animated-christmas-card-generated film
```

To check the edited file and all published views with Blender 5.3.1, select its animation scene explicitly. The edited version has a time-varying grain factor. The generated version retains the fixed factor and uses the default verifier.

```powershell
blender -b scenes/animated-christmas-card/animated-christmas-card.blend -S "Animated Christmas Card" --python-exit-code 1 -P scripts/animated-christmas-card/verify.py -- --edited scenes/animated-christmas-card/animated-christmas-card
```

## Post-processing

From the repository root, use the [FFmpeg service](../../docker/README.md#png-sequences-and-post-processing) to apply the optional `HomeMovie` profile for faded colour and subtle camera weave. The source MP4 stays unchanged.

```powershell
.\postprocess.ps1 animated-christmas-card -Source Generated -Profile HomeMovie
```

The result is `renders/animated-christmas-card/animated-christmas-card-generated-homemovie.mp4`. To grade an existing `scenes/animated-christmas-card/animated-christmas-card.mp4` without building or rendering, replace `-Source Generated` with `-Source Published`.
