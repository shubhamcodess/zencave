# ZenCave

**An endless cave lit by ten living paintings. None of them is a video.**

[Walk in](https://shubhamcodess.github.io/zencave/)

![A stone cave with a small fire on the floor and a glowing painting of a night camp on the wall](docs/cave.jpg)

Every painting is one still picture. No pixel ever moves. What changes is the colour that each pixel points to, many times a second, and the eye sees fire climb, snow fall and a river run. The paintings are also the lamps: turn down the fire in one and the rock around it goes dark.

| | |
|---|---|
| ![An evening river front with lit temples, crowds and boats](docs/ghats.jpg) | ![A red maple over a garden of raked sand](docs/maple.jpg) |
| Evening at the ghats, Varanasi | Maple over raked sand |

## How to walk

| | Computer | Phone |
|---|---|---|
| Walk | Scroll, or hold <kbd>W</kbd> | Slide up, and hold to keep going |
| Look | Drag | Slide sideways |
| Go to a painting | Click it, or walk up to it | Tap it, or walk up to it |
| Step back | <kbd>Esc</kbd> | Step back, on the scroll |

Each painting opens a paper scroll with its own sliders and its own sound. The marks at the bottom of the screen lead to any painting, also by keyboard. If your system asks for less movement, the cave holds still. Without 3D, the paintings come one at a time.

There is no way out. Past the last room you are back at the first or the second, by chance. Some things on the walls are worth pressing.

## How it works

- **Colour cycling.** Each painting is a map of 1600 by 1000 slot numbers, up to 57,000 different ones, plus a small table that says how each slot changes. A worker recolours the table about 30 times a second and the graphics chip looks the colours up. Games of the 1990s did this with 256 colours.
- **Light.** Each room was baked once: how much of six parts of its painting every piece of rock can see. As the painting changes, those six lights change with it.
- **An endless row.** The ten rooms end in the same passage, so any room can follow any other. Only the rooms around you are kept, so a long walk costs no more than a short one.
- **Small files.** The way in is about 1.8 MB and the first painting 1.2 MB more. The rest arrives as you walk: about 2.5 MB for a room with its painting.
- **No libraries, no build, no tracking.** Plain JavaScript and WebGL. The only thing it stores, in your own browser, is which hidden things you have found.

It needs a browser from 2023 or later.

## Run it

Any static server will do. Opening the file directly will not, because browsers don't let such a page load its paintings.

```sh
python3 -m http.server 8000
```

Then open http://localhost:8000.

## Where things are

```
index.html, style.css    the page
js/                      scene (drawing), walk, world (the endless row), easel and slots
                         (the paintings, in a worker), paintings, sound, app
paint/                   the ten paintings, and a still of each
room/                    the ten rooms: shape, relief, stone, light
look/                    paper, pebbles, lettering, icons
make/                    everything above, made from code (see make/README.md)
```

GitHub Pages serves the `main` branch as it is. Pushing to `main` puts it live.

## Credits

- Seven scenes were painted for this cave. Three are new versions, in our own strokes, of works long out of copyright: *The Starry Night* by Vincent van Gogh (1889), *Evening Snow at Kambara* by Utagawa Hiroshige, and *Water Lilies* by Claude Monet.
- The Varanasi ghats are an original composition, made after studying photographs of the evening aarti. None was traced.
- Lettering: IM FELL English by Igino Marini, under the SIL Open Font License. GitHub mark from Primer Octicons (MIT). Both licences are in `look/LICENSES.txt`.
- All sound is made in code as you listen.

No licence has been chosen for the rest yet, so all rights stay with the author.
