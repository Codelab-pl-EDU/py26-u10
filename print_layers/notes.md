# Notes – Print Layers

u10 · project week, 16–23 November 2026

## The New Thing – a circle on a grid

A pixel belongs to the circle when the squared distance from the centre is not
larger than the squared radius: `dx*dx + dy*dy <= r*r`. With the centre at
`(200, 200)` and a radius of 90 pixels, the pixel `(250, 200)` has
`dx*dx + dy*dy = 2500`, so it is inside; the pixel `(320, 200)` has `14400`,
so it is outside. Squaring avoids the square root, which saves one operation
and removes its rounding problem. For the outline I use the thin band
`inner*inner < dx*dx + dy*dy <= r*r`, so the inside of every circle stays
light.

## The New Thing – from millimetres to grams

The three factors are the cross-section area `pi * (d/2)**2` in square
millimetres, the filament length in millimetres, and the density of PLA,
`1.24 g/cm3`. For 1000 mm of 1.75 mm filament the area is about `2.405 mm2`,
the volume is `2405 mm3 = 2.405 cm3`, and the mass is
`2.405 * 1.24 = 2.98 g`. The unit that surprised me is mm3: one cubic
centimetre contains 1000 cubic millimetres, so the volume must be divided by
1000 before it is multiplied by a density given in g/cm3.

## Milestone 2 – which way up the side view is

Layer 1 is the bottom of the print and layer 20 is the top. I print the side
view from layer 20 down to layer 1, so the top of the print appears at the top
of the terminal and the bottom at the bottom. Printing in CSV order would put
layer 1 on the top line and show the model upside down; with my cone the
widest layer is on the top line.

## Questions I still have

- Why does a slicer use the extrusion width instead of the centre-line
  perimeter when it estimates filament? My model counts one line per layer, so
  it probably underestimates a real print with several walls.
- How much does the layer height change the estimate? I use 0.2 mm only to
  report the height, not to compute the volume.
