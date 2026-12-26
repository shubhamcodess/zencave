# How the cave is made

Nothing here is needed to run the site. These are the scripts that painted the pictures and cut the rock.

```sh
cd make
python3 -m pip install numpy scipy numba pillow
npm install
npm run prepare-tests     # unpacks the pictures for the tests
```

| Folder | What it does |
|---|---|
| `art/` | One painter for each painting. Each writes a large pack to `packs/`. `pack2.py <name>` turns a pack into the small file in `../paint/`, after checking in 24 lit states that nobody could see the difference. |
| `art/forest`, `art/falls` | The first two painters, for the camp and the waterfall. They write their pack beside themselves; copy it to `packs/campfire.json` or `packs/waterfall.json`. |
| `cave/` | `plan.py` says where everything stands. `bake-all.sh` shapes the ten rooms, places the stones, torches and pots, and bakes the light into `../room/`. About five minutes. |
| `gate/` | The mouth of the cave. `field.py` is the shape of the rock, `plants.py` the leaves, `scene.py` puts them together and lights them with Mitsuba 3 (`pip install mitsuba scikit-image`), and `pack.py` makes the files in `../gate/`. `bake-all.sh` runs it all, in about half an hour. |
| `ui/` | `logo.py` draws the logo and `logo_files.py` the files made from it. The paper, the pebbles, the scratches on the walls, the rock grain, and `places.py`, which holds every name and text and writes `../js/places.js`. Run `places.py` again whenever a file changes size. |
| `test/` | Runs the real page in a simulated browser with off-screen graphics. |

Run each script from its own folder, for example `cd art && python3 ghat.py && python3 pack2.py ghat`.

## Tests

On Linux without a screen, put `xvfb-run -a` in front.

```sh
cd test
node e2e_desk.js                                # a whole visit by mouse and keyboard
W=390 H=844 TOUCH=1 node e2e_phone.js           # by finger
ROOMS=26 node e2e_loop.js                       # a long walk, watching memory
node e2e_gate.js                                # the way in, step by step
MODE=flat FLAT=1 node e2e_rest.js               # no 3D; also calm, lostpaint, lostroom, noworker, hash, context
node walktest.js                                # forty rooms each way, without drawing
node snd.js                                     # how loud each sound is
```
