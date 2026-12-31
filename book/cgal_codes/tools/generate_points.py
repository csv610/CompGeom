#!/usr/bin/env python3
"""Generate OBJ/OFF point files for the CGAL examples."""

import argparse
import math
import random


def positive(value: str) -> float:
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("value must be positive")
    return number


def positive_count(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("count must be positive")
    return number


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate OBJ/OFF point files")
    parser.add_argument("-d", "--domain", required=True, choices=("square", "rectangle", "box", "cube", "sphere"))
    parser.add_argument("-n", "--count", required=True, type=positive_count)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-f", "--format", required=True, choices=("obj", "off"))
    parser.add_argument("-s", "--side", type=positive)
    parser.add_argument("-W", "--width", type=positive)
    parser.add_argument("-H", "--height", type=positive)
    parser.add_argument("-D", "--depth", type=positive)
    parser.add_argument("-r", "--radius", type=positive)
    parser.add_argument("--seed", type=int, default=None)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    side = args.side or 1.0
    radius = args.radius or 1.0
    points = []
    for _ in range(args.count):
        if args.domain == "square":
            points.append((rng.uniform(0, side), rng.uniform(0, side)))
        elif args.domain == "rectangle":
            if args.width is None or args.height is None:
                parser.error("rectangle requires --width and --height")
            points.append((rng.uniform(0, args.width), rng.uniform(0, args.height)))
        elif args.domain == "box":
            if None in (args.width, args.height, args.depth):
                parser.error("box requires --width, --height, and --depth")
            points.append((rng.uniform(0, args.width), rng.uniform(0, args.height), rng.uniform(0, args.depth)))
        elif args.domain == "cube":
            points.append(tuple(rng.uniform(0, side) for _ in range(3)))
        else:
            while True:
                point = tuple(rng.uniform(-radius, radius) for _ in range(3))
                if math.fsum(value * value for value in point) <= radius * radius:
                    points.append(point)
                    break
    with open(args.output, "w", encoding="utf-8") as output:
        if args.format == "off":
            output.write(f"OFF\n{len(points)} 0 0\n")
        for point in points:
            coordinates = (*point, 0.0) if len(point) == 2 else point
            values = " ".join(f"{value:.17g}" for value in coordinates)
            output.write(("v " if args.format == "obj" else "") + values + "\n")
    print(f"generated {len(points)} points in a {args.domain} and wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
