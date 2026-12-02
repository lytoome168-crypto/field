# field

[![smoke](https://github.com/lytoome168-crypto/field/actions/workflows/smoke.yml/badge.svg)](https://github.com/lytoome168-crypto/field/actions/workflows/smoke.yml)

**One scalar field, many worlds.** A generative-art engine for your terminal, in one file, with zero dependencies.

```text
█▀▀ █ █▀▀ █   █▀▄
█▀  █ █▀▀ █   █ █
▀   ▀ ▀▀▀ ▀▀▀ ▀▀
```

A terminal is a grid of cells and a palette. `field` treats both as an instrument.
Seven worlds — plasma, fire, ripples, a tunnel, two fractals, and Conway's Game of
Life — are all produced by the same tiny contract:

```text
f(x, y, t) -> [0, 1]
```

Everything a field emits goes through one shared palette and one renderer. Colour is
applied as truecolor **half-blocks** (`▀`), so every character carries two pixels and
the result looks less like ASCII art and more like a tiny window into something alive.

## Run it

```bash
git clone https://github.com/lytoome168-crypto/field.git
cd field
python field.py
```

Python 3.8 or newer. No `pip install`, no `requirements.txt`, no virtualenv.
A truecolor terminal is all you need — Windows Terminal, iTerm2, GNOME Terminal, and
most modern emulators qualify. Press `q` to quit.

## Modes

| Key | Mode | What it is |
|-----|------|------------|
| `1` | `plasma` | interference of four drifting sines |
| `2` | `fire` | a heat field that rises, cools, and never repeats |
| `3` | `ripples` | three moving sources, one interference pattern |
| `4` | `tunnel` | an infinite corridor, courtesy of `atan2` |
| `5` | `mandelbrot` | escape-time over the whole set, breathing |
| `6` | `julia` | `c` orbits a boundary point; the set does the rest |
| `7` | `life` | Conway's rule, painted by the age of each cell |

## Controls

| Key | Action |
|-----|--------|
| `n` | next mode |
| `1`–`7` | jump to a mode |
| `p` | next palette |
| `space` | pause (freezes fire and life, too) |
| `q` | quit |

## Palettes

`ember` · `ocean` · `neon` · `sunset` · `toxic` · `mono`

All seven fields share them, so a palette change repaints the entire instrument.

## Stills

Any frame can be rendered to plain text — handy for screenshots, CI, or a terminal
that dislikes escape sequences:

```bash
python field.py --mode plasma --frame 150 --size 72x16 --no-color
python field.py --mode fire   --frame 150 --size 72x16 --no-color
```

`plasma`

```text
*++==---::...                   ....::::-----========++++++=============
==--:::...              .....::::----===++++++******++++++====------::::
-:::.................:::::::----====++++*****#######****+++===---::::...
::::......:::::::::::----------======++++******#######****+++===--:::::.
::::::::--------------------------=======+++++++************++++===----:
------================---------==================+++++***********++++===
-====++++*****+++++============+++++++++============+++***##########****
=+++****######****++++=====++++********+++==========+++**##%%%%%%%%%%###
++**####%%%%%###***+++=======+++++***++++==========++**##%%@@@@@@@@@@%%%
***###%%%%%%%%###**+++===---------------------====++**#%%@@@@@@@@@@@@%%%
***####%%%%%%####**++==---:::::::::::::::----===++*##%%@@@@@@@@@@@@%%%##
+*******#####****+++===---:::::...:::::---===++**##%%%@@@@@@@@@@%%###**+
++++++++++++++=======-----::::::::----===+++**###%%%%@@@@%%%%%##***++===
===-----:::::::::::::::::::::-----====+++****######%######***+++===-----
==--::....            .....::::---====+++++**********+++++====------:::-
==--::..                   ...::::----================---------:::------
```

`fire`

```text
                                                                        
              ..                                                        
            ..... ..                           ..                      .
.. . ........:::::....             .. ..    . :...    ...    .....    ..
.. :...:....::::::::.....  ..   ......... . .::::... ........:::.... .::
:::::.:::::::------::::....... .:.:::::.::: ::--::..:::::...:::::::..::-
-::-----:--:--------:::::.::: :.---::::::-:::----:::::---:.::---:--.::-=
------=----=========:-:-:.----:--==:---:---:-===--::-------:--==:=--::==
=-======--====++========:-------=====--=======++=-:--======:=======-===+
+-===+++-=++++++++++++++======--+++++-=+==++-++++---==========+++++++=++
+++++++**=++*****+++++++++==++++**+++++++=*******++-++++++++=+*++++*****
***++***************+****+==+*+*******=************+++++*=*+=****+******
#***+#############********==*#####***#############**+****##+####***#####
##*#################*######+#######*############%%*###**#########+##%%##
%%%%%%%%%%%%%%%%%%%%*%%##%*%%%%%%%%%%%%%%%%#%%%%%%%%%%**%%%%%%%%#%%%%%%%
%%@%%%%@%%%%%%@%%%%%%@%%%%@@%%%%@%@%@%%%%%%%%@%%@@@%%@@%%@@%%%%%%%%@@%@%
```

`tunnel`

```text
@@%%%##*++=-::..     .::-=+*#%@@@@%%#*+=-:..     .::-=++*##%%%@@@@@@@%%%
@@@@@@%%##*+==-:..    ..:-+*#%%@@@%#*+=-:.    ..:-=+**#%%@@@@@@@%%%##***
%%%@@@@@@%%##*+=-:..    .:-+*#%@@@%#+=-..   .:-=+*#%%@@@@@@%%##**++==---
++**##%%@@@@@%%#*+=-:.   .:=+#%@@%#*=:.   .-=+*%%@@@@%%##*++==--::....  
::--==++*##%%@@@@%#*+=:.  .:=*%@@%*=:  .:=*#%@@@%#**+=-::...           .
     ...::-=++*#%%@@@%#+-.  .=#@@#=. .=*%@@%*+=:..       ....::::-----==
:....        ...:-=+*%@@@#+-  -#@+ .*@#=:   .:--==++*****########%%%%%%%
**++++===---:::...    ..-=*%@#- **=:%+:::--=++**####%%%%%%%%%@@@@@@@@@@@
@@@@@@@@@@@%%%%%%%%%####**++=--:::+%:=** -#@%*=-..    ...:::---===++++**
%%%%%%%########*****++==--:.   :=#@*. +@#-  -+#@@@%*+=-:...        ....:
==-----::::....       ..:=+*%@@%*=. .=#@@#=.  .-+#%@@@%%#*++=-::...     
.           ...::-=+**#%@@@%#*=:.  :=*%@@%*=:.  .:=+*#%@@@@%%##*++==--::
  ....::--==++*##%%@@@@%%*+=-.   .:=*#%@@%#+=:.   .:-=+*#%%@@@@@%%##**++
---==++**##%%@@@@@@%%#*+=-:.   ..-=+#%@@@%#*+-:.    ..:-=+*##%%@@@@@@%%%
***##%%%@@@@@@@%%#**+=-:..    .:-=+*#%@@@%%#*+-:..    ..:-==+*##%%@@@@@@
%%%@@@@@@@%%%##*++=-::.     ..:-=+*#%%@@@@%#*+=-::.     ..::-=++*##%%%@@
```

`julia`

```text
.....................:::::::::::::::::::::::::::::::::::::::::::::::::::
.............::::::::::::::::::::::---* +---::::::::::::::::::::::::::::
......:::::::::::::::::::::::::--*%#*#   %*=---------------:::::::-----:
::::::::::::::::::::::::::::::-----*  +++++++*#+===++@+*=-----%====+++=-
::::::::::::::::::::::::::::--------=#*%+ ***####  #% **++===+++  #@   #
:::::::::::::::::-------------=# %# ++++*%## %        #***++++++++*#* **
::::::::::::---+++=#*---------==* #++++# #*###% %%%%#  *++#*#+=----=*#%-
::::::::::---=+* #%%+=+##%#++=====++++ #%%#*** #%**# ++===---------:::::
:::::---------===++ #**%# ***#%%# ++++=====++#%##+=+%%# *+=---::::::::::
-%#*=----=+#*#++*  #%%%% %###*# #++++# *==---------*#=+++---::::::::::::
** *#*++++++++***#        % ##%*++++ #% #=-------------:::::::::::::::::
#   @#  +++===++** %#  ####*** +%*#=--------::::::::::::::::::::::::::::
-=+++====%-----=*+@++===+#*+++++++  *-----::::::::::::::::::::::::::::::
:-----:::::::---------------=*%   #*#%*--:::::::::::::::::::::::::......
::::::::::::::::::::::::::::---+ *---::::::::::::::::::::::.............
:::::::::::::::::::::::::::::::::::::::::::::::::::.....................
```

## Options

| Flag | Meaning |
|------|---------|
| `--mode NAME` | starting field (default `plasma`) |
| `--palette NAME` | colour map (default `ember`) |
| `--fps N` | target frames per second (default `24`) |
| `--size WxH` | fix the art area instead of filling the terminal |
| `--frame N` | render one still after N steps and exit |
| `--seed N` | seed for `fire` / `life` (default `7`) |
| `--no-color` | plain text, no ANSI escapes |
| `--list` | list fields and palettes |
| `--version` | print the version |

## How it works

A field owns a whole frame and answers one question: what is the value at `(x, y)` now?

```python
def frame(self, w, h, t):
    ...
    return grid  # h rows of w values, each in [0, 1]
```

Most fields are pure functions of position and time. Two are stateful — `fire` diffuses a
heat grid against gravity, and `life` steps a toroidal cellular automaton — so still
renders "warm up" the simulation before capturing the frame.

The renderer samples at half-block resolution: two vertical pixels per character, top
pixel as foreground, bottom as background. Palette lookups are 256-entry LUTs, and ANSI
colour pairs are cached, so a 200×50 frame stays cheap to paint.

## Project layout

```text
field.py                  the whole engine
tests/test_field.py       field contract, palettes, renderer, CLI
.github/workflows/smoke.yml
```

Adding a field takes about fifteen lines: subclass `Field`, implement `frame`, and
register it in `FIELDS`.

## License

MIT — see [LICENSE](LICENSE).
