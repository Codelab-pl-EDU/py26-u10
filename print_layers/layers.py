#!/usr/bin/env python3
"""Print Layers: side view, top view and filament estimate."""

import csv
import math


LAYERS_FILE = "layers.csv"
TOP_FILE = "top.pgm"
ESTIMATE_CSV = "estimate.csv"
ESTIMATE_TXT = "estimate.txt"

SIDE_COLUMNS = 30
IMAGE_SIZE = 400
IMAGE_MARGIN = 20
LAYER_HEIGHT_MM = 0.2
PLA_DENSITY = 1.24
DEFAULT_DIAMETER_MM = 1.75
WALL_MM = 0.3


def read_layers(path):
    """Read the layer number and radius from the CSV file."""
    layers = []
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        next(reader, None)  # skip the header
        for row in reader:
            if len(row) < 2:
                continue
            layer = int(row[0])
            radius = float(row[1])
            layers.append((layer, radius))
    return layers


def build_rows(layers):
    """Compute every perimeter and the running total."""
    rows = []
    total_mm = 0.0
    for layer, radius in layers:
        perimeter = 2 * math.pi * radius
        total_mm += perimeter
        rows.append((layer, radius, perimeter, total_mm))
    return rows, total_mm


def find_max_radius(rows):
    """Return the widest radius without using a shortcut."""
    max_radius = 0.0
    for layer, radius, perimeter, total in rows:
        if radius > max_radius:
            max_radius = radius
    return max_radius


def show_layers(rows):
    """Print one line per layer with its radius and perimeter."""
    print("Reading %s (%d layers)" % (LAYERS_FILE, len(rows)))
    for layer, radius, perimeter, total in rows:
        print("Layer %2d  radius %5.1f mm  perimeter %6.1f mm"
              % (layer, radius, perimeter))


def show_side_view(rows):
    """Draw two bars per layer, widest at the top."""
    max_radius = find_max_radius(rows)
    print("")
    print("Side view (%d columns per side)" % SIDE_COLUMNS)
    for layer, radius, perimeter, total in reversed(rows):
        width = int(radius / max_radius * SIDE_COLUMNS + 0.5)
        if width < 1:
            width = 1
        if width > SIDE_COLUMNS:
            width = SIDE_COLUMNS
        print(" " * (SIDE_COLUMNS - width) + "#" * width
              + "|" + "#" * width)


def ask_diameter():
    """Ask for the filament diameter; Enter keeps 1.75 mm."""
    try:
        text = input("Filament diameter in mm [1.75]: ").strip()
    except EOFError:
        text = ""
    if text == "":
        return DEFAULT_DIAMETER_MM
    try:
        diameter = float(text)
    except ValueError:
        print("Not a number; using the default 1.75 mm.")
        return DEFAULT_DIAMETER_MM
    if diameter <= 0:
        print("The diameter must be positive; using the default 1.75 mm.")
        return DEFAULT_DIAMETER_MM
    return diameter


def filament_estimate(total_mm, diameter):
    """Turn a filament length into area, volume and mass."""
    area_mm2 = math.pi * (diameter / 2.0) ** 2
    volume_mm3 = area_mm2 * total_mm
    volume_cm3 = volume_mm3 / 1000.0
    mass_g = volume_cm3 * PLA_DENSITY
    if mass_g > 0:
        prints_per_kg = int(1000.0 / mass_g)
    else:
        prints_per_kg = 0
    return area_mm2, volume_mm3, volume_cm3, mass_g, prints_per_kg


def write_top_view(rows):
    """Write the top view as a P2 PGM picture."""
    max_radius = find_max_radius(rows)
    center = IMAGE_SIZE // 2
    scale = (IMAGE_SIZE / 2.0 - IMAGE_MARGIN) / max_radius

    pixels = []
    for y in range(IMAGE_SIZE):
        line = []
        for x in range(IMAGE_SIZE):
            line.append(255)
        pixels.append(line)

    for layer, radius, perimeter, total in rows:
        radius_px = radius * scale
        wall_px = int(scale * WALL_MM + 0.5)
        if wall_px < 1:
            wall_px = 1
        inner_px = radius_px - wall_px
        if inner_px < 0:
            inner_px = 0.0
        inner_sq = inner_px * inner_px
        outer_sq = radius_px * radius_px

        for y in range(IMAGE_SIZE):
            dy = y - center
            dy_sq = dy * dy
            line = pixels[y]
            for x in range(IMAGE_SIZE):
                dx = x - center
                distance_sq = dx * dx + dy_sq
                if inner_sq < distance_sq <= outer_sq:
                    line[x] = 0

    # Mark the centre with a small cross.
    for offset in range(-2, 3):
        pixels[center][center + offset] = 0
        pixels[center + offset][center] = 0

    with open(TOP_FILE, "w", encoding="utf-8") as handle:
        handle.write("P2\n")
        handle.write("%d %d\n" % (IMAGE_SIZE, IMAGE_SIZE))
        handle.write("255\n")
        for line in pixels:
            handle.write(" ".join(str(value) for value in line))
            handle.write("\n")


def write_estimate_csv(rows):
    """Write one row per layer with the running total."""
    with open(ESTIMATE_CSV, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["layer", "radius_mm", "perimeter_mm",
                         "length_total_mm"])
        for layer, radius, perimeter, total in rows:
            writer.writerow([layer, "%.1f" % radius,
                             "%.2f" % perimeter, "%.2f" % total])


def write_estimate_txt(rows, total_mm, diameter, volume_cm3, mass_g,
                       prints_per_kg):
    """Write the totals that belong to the estimate."""
    height_mm = len(rows) * LAYER_HEIGHT_MM
    with open(ESTIMATE_TXT, "w", encoding="utf-8") as handle:
        handle.write("layers: %d\n" % len(rows))
        handle.write("height: %.1f mm\n" % height_mm)
        handle.write("length: %.2f mm\n" % total_mm)
        handle.write("filament diameter: %.2f mm\n" % diameter)
        handle.write("volume: %.2f cm3\n" % volume_cm3)
        handle.write("mass: %.2f g\n" % mass_g)
        handle.write("prints per kilogram: %d\n" % prints_per_kg)


def show_last_estimate_row():
    """Read the estimate back and print its last row."""
    with open(ESTIMATE_CSV, newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    print("Last row of %s: %s" % (ESTIMATE_CSV, ", ".join(rows[-1])))


def main():
    layers = read_layers(LAYERS_FILE)
    rows, total_mm = build_rows(layers)

    show_layers(rows)
    show_side_view(rows)

    print("")
    print("Total filament length: %.2f mm (%.2f m)"
          % (total_mm, total_mm / 1000.0))

    diameter = ask_diameter()
    area_mm2, volume_mm3, volume_cm3, mass_g, prints_per_kg = \
        filament_estimate(total_mm, diameter)
    print("Filament diameter: %.2f mm" % diameter)
    print("Cross-section: %.2f mm2" % area_mm2)
    print("Volume: %.2f cm3" % volume_cm3)
    print("Mass: %.2f g" % mass_g)
    print("Prints per kilogram: %d" % prints_per_kg)

    write_top_view(rows)
    print("")
    print("Saved %s (%dx%d)" % (TOP_FILE, IMAGE_SIZE, IMAGE_SIZE))

    write_estimate_csv(rows)
    print("Saved %s (%d rows)" % (ESTIMATE_CSV, len(rows)))

    write_estimate_txt(rows, total_mm, diameter, volume_cm3, mass_g,
                       prints_per_kg)
    print("Saved %s" % ESTIMATE_TXT)
    print("")

    with open(ESTIMATE_TXT, encoding="utf-8") as handle:
        print(handle.read().rstrip())
    print("")
    show_last_estimate_row()


if __name__ == "__main__":
    main()
