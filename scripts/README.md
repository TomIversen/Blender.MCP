# Sceneskript

Legg bygge-, animasjons-, render- og kontrollskriptene for hver Blender-scene i sin egen mappe under `scripts/`. Bruk samme mappenavn under [scener/](../scener/) for Blender-filer og rendere. Kjør kommandoene fra roten av repoet.

## Hytte i en snøkule

- [bygg_scene.py](snokule/bygg_scene.py) bygger scenen og lagrer en redigerbar Blender-fil.
- [animer_scene.py](snokule/animer_scene.py) legger til kamerarunden og snøfallet. Byggeskriptet kjører det automatisk.
- [render_video.py](snokule/render_video.py) renderer animasjonen til MP4. Velg `--enhet CUDA` for å bruke et kompatibelt NVIDIA-kort.
- [kontroller_scene.py](snokule/kontroller_scene.py) sjekker kamerarunden og snøfallet. Det kan også kontrollere videoen og rendere tre kameravinkler.

```powershell
blender -b --factory-startup --python-exit-code 1 --python scripts/snokule/bygg_scene.py
blender -b "scener/snokule/Hytte i en snokule - generert.blend" --python-exit-code 1 --python scripts/snokule/render_video.py -- "scener/snokule/Snokule - generert.mp4"
blender -b "scener/snokule/Hytte i en snokule - generert.blend" --python-exit-code 1 --python scripts/snokule/kontroller_scene.py -- --video "scener/snokule/Snokule - generert.mp4"
```
