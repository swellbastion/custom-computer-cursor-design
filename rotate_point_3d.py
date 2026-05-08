#!/usr/bin/env python3
"""Rotate a 3D point and output its orthographic 2D projection."""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def __add__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> "Vec3":
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)

    def dot(self, other: "Vec3") -> float:
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def normalized(self) -> "Vec3":
        length = math.sqrt(self.dot(self))
        if length == 0:
            raise ValueError("Axis percentages cannot all be 0.")
        return Vec3(self.x / length, self.y / length, self.z / length)


def parse_vec3(value: str) -> Vec3:
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("Expected three comma-separated numbers, like 10,20,0.")

    try:
        x, y, z = (float(part) for part in parts)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Vector values must be numbers.") from exc

    return Vec3(x, y, z)


def parse_json_point(value: object, index: int) -> Vec3:
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"Point {index} must be an array of 3 numbers.")

    try:
        x, y, z = (float(part) for part in value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Point {index} must contain only numbers.") from exc

    return Vec3(x, y, z)


def load_points_file(path: str) -> list[Vec3]:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValueError(f"Could not read points file: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Could not parse JSON: {exc}") from exc

    if not isinstance(data, list):
        raise ValueError("Points file must contain a JSON array.")

    return [parse_json_point(value, index) for index, value in enumerate(data)]


def rotate_point(point: Vec3, pivot: Vec3, axis_percentages: Vec3, angle_degrees: float) -> Vec3:
    """Rotate point around pivot using Rodrigues' rotation formula."""
    axis = axis_percentages.normalized()
    radians = math.radians(angle_degrees)
    relative = point - pivot

    cos_a = math.cos(radians)
    sin_a = math.sin(radians)

    rotated = (
        relative * cos_a
        + axis.cross(relative) * sin_a
        + axis * (axis.dot(relative) * (1 - cos_a))
    )

    return rotated + pivot


def prompt_vec3(label: str) -> Vec3:
    while True:
        try:
            return parse_vec3(input(f"{label} (x,y,z): "))
        except argparse.ArgumentTypeError as exc:
            print(f"Invalid value: {exc}")


def prompt_float(label: str) -> float:
    while True:
        try:
            return float(input(f"{label}: "))
        except ValueError:
            print("Invalid value: expected a number.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Rotate a 3D point around a pivot, then output the orthographic 2D "
            "projection for manually transforming SVG points."
        ),
    )
    parser.add_argument("--point", type=parse_vec3, help="Point to rotate, like 13.523,46.773,0")
    parser.add_argument(
        "--points-file",
        help="JSON file containing points as an array of [x,y,z] arrays.",
    )
    parser.add_argument("--pivot", type=parse_vec3, help="Point to rotate around, like 250,250,0")
    parser.add_argument(
        "--axis",
        type=parse_vec3,
        help="Rotation axis as x,y,z percentages/weights, like 0,100,0 or 50,50,0",
    )
    parser.add_argument("--angle", type=float, help="Rotation amount in degrees")
    parser.add_argument("--precision", type=int, default=3, help="Decimal places to print")
    return parser


def format_vec2(point: Vec3, precision: int) -> str:
    return f"{point.x:.{precision}f},{point.y:.{precision}f}"


def format_svg_point(point: Vec3, precision: int) -> str:
    return f"{point.x:.{precision}f} {point.y:.{precision}f}"


def print_single_point(rotated: Vec3, precision: int) -> None:
    print("orthographic 2d:")
    print(f"x: {rotated.x:.{precision}f}")
    print(f"y: {rotated.y:.{precision}f}")
    print(f"svg: {format_svg_point(rotated, precision)}")
    print(f"csv: {format_vec2(rotated, precision)}")
    print()
    print("rotated 3d:")
    print(f"x: {rotated.x:.{precision}f}")
    print(f"y: {rotated.y:.{precision}f}")
    print(f"z: {rotated.z:.{precision}f}")
    print(f"csv3d: {rotated.x:.{precision}f},{rotated.y:.{precision}f},{rotated.z:.{precision}f}")


def print_batch_points(rotated_points: list[Vec3], precision: int) -> None:
    print("orthographic 2d points:")
    for point in rotated_points:
        print(format_svg_point(point, precision))

    print()
    print("json2d:")
    print("[")
    for index, point in enumerate(rotated_points):
        comma = "," if index < len(rotated_points) - 1 else ""
        print(f"  [{format_vec2(point, precision)}]{comma}")
    print("]")

    print()
    print("json3d:")
    print("[")
    for index, point in enumerate(rotated_points):
        comma = "," if index < len(rotated_points) - 1 else ""
        print(f"  [{point.x:.{precision}f},{point.y:.{precision}f},{point.z:.{precision}f}]{comma}")
    print("]")


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.point is not None and args.points_file is not None:
        parser.error("Use either --point or --points-file, not both.")

    if args.points_file is not None:
        try:
            points = load_points_file(args.points_file)
        except ValueError as exc:
            parser.error(str(exc))
    elif args.point is not None:
        points = [args.point]
    else:
        points = [prompt_vec3("Point to rotate")]

    pivot = args.pivot if args.pivot is not None else prompt_vec3("Pivot point")
    axis = args.axis if args.axis is not None else prompt_vec3("Axis percentages")
    angle = args.angle if args.angle is not None else prompt_float("Rotation amount in degrees")

    try:
        rotated_points = [rotate_point(point, pivot, axis, angle) for point in points]
    except ValueError as exc:
        parser.error(str(exc))

    precision = max(args.precision, 0)
    if len(rotated_points) == 1 and args.points_file is None:
        print_single_point(rotated_points[0], precision)
    else:
        print_batch_points(rotated_points, precision)


if __name__ == "__main__":
    main()
