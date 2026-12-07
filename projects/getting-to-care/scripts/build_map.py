"""Render the council-area map used in the Power BI report."""

from math import cos, radians

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path

from build_dashboard import ROOT, dashboard_data


def polygon_patch(polygons, face, edge, weight):
    vertices = []
    codes = []
    for polygon in polygons:
        for ring in polygon:
            vertices.extend(ring)
            codes.extend([Path.MOVETO, *([Path.LINETO] * (len(ring) - 2)), Path.CLOSEPOLY])
    return PathPatch(Path(vertices, codes), facecolor=face, edgecolor=edge, linewidth=weight)


def main():
    data = dashboard_data()
    areas = {row["code"] for row in data["areas"]}
    figure = plt.figure(figsize=(7.34, 5.38), facecolor="#e5f0ee")
    ax = figure.add_axes([0.02, 0.055, 0.96, 0.93])
    ax.set_facecolor("#e5f0ee")
    ax.set_aspect(1 / cos(radians(35)))
    ax.set_xlim(137.75, 141.18)
    ax.set_ylim(-36.86, -33.62)
    ax.axis("off")
    for item in sorted(data["boundaries"], key=lambda feature: feature["id"] in areas):
        shaded = item["id"] in areas
        ax.add_patch(polygon_patch(
            item["geometry"]["coordinates"], "#92c7b3" if shaded else "#f6faf8",
            "#4c896f" if shaded else "#c3d5cf", 0.85 if shaded else 0.45,
        ))
    adelaide = next(item for item in data["boundaries"] if item["id"] == "40070")
    ring = adelaide["geometry"]["coordinates"][0][0]
    lon, lat = (sum(values) / len(values) for values in zip(*ring))
    ax.plot(lon, lat, "o", markersize=4, color="#15342d")
    ax.annotate("Adelaide", (lon, lat), xytext=(6, 3), textcoords="offset points", fontsize=10, color="#15342d")
    figure.text(.035, .032, "■ Listed Medical Bus council areas", fontsize=10, color="#153f34")
    target = ROOT / "power-bi" / "Getting to Care.Report" / "StaticResources" / "RegisteredResources" / "service-areas.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(target, dpi=150, facecolor=figure.get_facecolor())
    plt.close(figure)


if __name__ == "__main__":
    main()
