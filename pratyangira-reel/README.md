# Pratyangira reel (code to video)

An old man vanished in Turahalli. 1080x1920, 60fps, about 118 seconds. Every picture is computed by the Python in `src/`. No image or video model is used anywhere. The only AI output is the narrator's voice (ElevenLabs).

## How a frame is made

1. **Sculpt.** Characters, idols, temples, trees and props are signed distance fields and procedural meshes in numpy (`sdf.py geo.py lion.py body.py gold.py human.py divine.py props.py props2.py`).
2. **Light.** Each set is path traced (Blender's Cycles as a Python module, no AI denoiser). Every lamp, sun and fire is stored as its own light group (`sets.py sets2.py sets3.py bake.py`).
3. **Paint.** A filter written for this film adds toon bands, ink lines and brush strokes (`npr.py`).
4. **Direct.** `shots.py` moves the camera through the plates using their depth, flickers every flame, and adds rays, fog, embers, water and falling petals. `comp.py` is the OpenGL compositor and film grade.
5. **Letter.** `titles.py` and `timeline.py` hold titles, word-timed captions and the edit.
6. **Score.** `sound.py` synthesises the tanpura, veena, flute, bells, conch, drums, fire, birds, train, thunder and roar, then mixes them under the voice.

## Rebuild

```
pip install bpy numpy scipy opencv-python-headless moderngl scikit-image pillow
cd src
python models.py                              # sculpt the six deities
./bakeall.sh                                  # plates, about 3 hours on 4 cores
python sound.py                               # audio/mix.wav
python render.py 3                            # frames, one file per shot, about 1 second each
python render.py mux reel.mp4                 # join with the mix
python film.py preview sheet.png s9c@.2,.5    # look at any shot
```

Paths to the scratch folder are set at the top of each file (`S=`).

## Before publishing

- The Turahalli temple family's story (bag, ten acres, Palakkad reading, February 2008) comes from the supplied script. It was not confirmed from an independent source, so it is labelled `TEMPLE FAMILY ACCOUNT` on screen.
- The Sharabha and Narasimha passage is labelled `SHAIVA TRADITION`.
- The temple, idol and people are artistic depictions, not likenesses.

Fonts: Cinzel and Poppins (SIL Open Font License, texts in `fonts/`).
