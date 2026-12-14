# Living Christmas Card

[Scene brief](BRIEF.md) · [Blender model](living-christmas-card.blend) · [Still](living-christmas-card.png) · [Motion study](living-christmas-card.mp4)

<img src="living-christmas-card.png" alt="A pop-up winter village with a lit spruce, a train and a frozen pond on a candlelit table" width="320">

The first model tests the folding cover, three mountain layers, eight buildings and a moving train. Scrub frames 145–249 to see the village unfold and 384–480 for the train. Edit the Norwegian text on Inscription and Greeting.

The 720-frame timeline reserves space for the full story. The ten-second preview plays the first twenty seconds at double speed. The still uses frame 466. The nearest preview sample is frame 117. The folds use simplified hinges and scale animation. Some paper layers overlap during opening. The final railway, figures, snowfall, aurora, additional cameras and closing sequence remain in development.

| Blender 5.3.1 · CPU Cycles | Elapsed including startup |
| --- | --- |
| Build and save | 0.97 s |
| Still, 1600 × 1000 | 11.96 s |
| Preview, 640 × 400, 120 frames at 12 fps | 111.51 s |

Design, scripting and live editing time were untracked.

[Builder](../../scripts/living-christmas-card/build_scene.py) · [MCP script](../../scripts/living-christmas-card/show_live.py) · [Preview](../../scripts/living-christmas-card/preview.py) · [Commands](../../scripts/README.md#living-christmas-card)
