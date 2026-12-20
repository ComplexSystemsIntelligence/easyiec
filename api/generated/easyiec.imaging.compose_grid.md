> Tile images into one labelled gallery image (used for VLM judges and reports). Printed in a badge at the top-left corner of each tile. Columns (default: ceil(sqrt(n))).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.imaging.compose_grid.html

# easyiec.imaging.compose_grid

easyiec.imaging.compose_grid(*images*, *labels=None*, *ncols=None*, *tile=256*, *pad=8*, *label_size=None*, *background=(255,255,255)*, *highlight=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/imaging.html#compose_grid)

Tile images into one labelled gallery image (used for VLM judges and reports).

Parameters:

**images**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``arrays`

**labels**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Printed in a badge at the top-left corner of each tile.

**ncols**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Columns (default: `ceil(sqrt(n))`).

**tile**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Side of a tile in pixels.

**highlight**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

`{index:(r,g,b)}` coloured frames (e.g. selected individuals).
