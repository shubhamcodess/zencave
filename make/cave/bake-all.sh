#!/bin/sh
# shapes, furnishes and lights all ten rooms, then writes down the new file sizes
cd "$(dirname "$0")" && python3 shape.py && python3 props.py && python3 bake.py && python3 mouth.py && python3 bake.py 10 && cd ../ui && python3 way_back.py && python3 places.py && echo "All ten rooms are done."
