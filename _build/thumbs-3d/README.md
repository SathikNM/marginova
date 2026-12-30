# 3D course pictures
Made with Blender's Python module: `pip install bpy pillow numpy` (Python 3.13).

1. `TH=4 python course.py 1600 10 /tmp/out.png COURSEID` draws one course. The table `D` in `course.py` sets the background, colours, main object, side and words.
2. `python post.py /tmp/out.png ../../assets/thumbs/COURSEID.jpg 1120` adds the glow and logo and saves the web copy.
3. `node _build/build.mjs` updates the picture version in the pages.

- `env.py`: colours (`PAL`) and backgrounds. `objs.py`: the main objects. `lib3d.py`: shared shapes and materials.
- `foundations.py`, `prompting.py`, `kpi.py` and `cash.py` are single scenes: `TH=4 python kpi.py 1600 20 /tmp/out.png`.
- For a new course, add a line to `D`, add an object to `objs.py`, and add the id to `cinematic` in `_build/thumbs.mjs`.
