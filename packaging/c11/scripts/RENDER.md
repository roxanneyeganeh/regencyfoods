# Rendering the spin from nothing but this repository

Everything needed is here: the textures the film uses are in `../assets/tex`, the typeface in
`../assets/fonts`. No file from any session is required.

```bash
/usr/bin/python3.11 -m venv ~/bl311
~/bl311/bin/pip install -q bpy pillow numpy          # bpy 5.0.1; there is no blender binary

mkdir -p ~/blend/tex ~/fonts
cp packaging/c11/scripts/{scene,spin_c11,spin_c11_4k,spin_grade}.py ~/blend/
cp packaging/c11/assets/tex/*.png ~/blend/tex/
cp packaging/c11/assets/fonts/LibreFranklin.ttf ~/fonts/

~/bl311/bin/python ~/blend/spin_c11_4k.py        # 102 frames, 3840x2160, ~3m07s a frame
~/bl311/bin/python -I ~/blend/spin_grade.py      # lays the grounds in and encodes
```

`spin_c11.py` is the same film at 1920x1080 (~44s a frame). Either script takes frame numbers
as arguments to render only those: `spin_c11_4k.py 0 51` does frames 0 and 51.

The frames come out with nothing behind the pack - the backdrop never lit anything, so it is
laid in afterwards by `spin_grade.py`, where the colourways live. Point `spin_grade.FRAMES` at
`renders/spin-c11-4k` for the 4K frames.

On two cores the 4K pass is about five and a half hours. Nothing here needs a GPU.
