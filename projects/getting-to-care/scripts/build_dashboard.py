"""Build the dashboard data and optionally make a standalone HTML copy."""

import argparse
import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DOCS = ROOT / "docs"


def csv_rows(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def number(value):
    return int(value) if value else None


def dashboard_data():
    annual = []
    for row in csv_rows("annual_transport.csv"):
        annual.append({
            "year": row["financial_year"],
            "endYear": int(row["financial_year_end"][:4]),
            "program": row["program"],
            "trips": number(row["reported_community_transport_trips"]),
            "medicalTrips": number(row["reported_medical_bus_trips"]),
            "clients": number(row["reported_clients_served"]),
            "hours": number(row["reported_transport_volunteer_hours"]),
            "source": row["annual_report"],
            "pages": row["pdf_pages"],
            "note": row["reporting_notes"],
        })
    annual.sort(key=lambda row: row["endYear"])
    years = {row["endYear"] for row in annual}
    if len(years) != len(annual):
        raise ValueError("Each financial year must have one annual transport row.")
    for row in annual:
        counts = (row["trips"], row["medicalTrips"], row["clients"], row["hours"])
        if row["trips"] is None or any(n is not None and n < 0 for n in counts):
            raise ValueError(f"Invalid transport counts for {row['year']}.")
        if row["medicalTrips"] is not None and row["medicalTrips"] > row["trips"]:
            raise ValueError(f"Medical Bus trips exceed the reported total for {row['year']}.")

    boundaries = json.loads((DATA / "sa_lga_boundaries.geojson").read_text(encoding="utf-8"))["features"]
    lga_by_code = {feature["id"]: feature["properties"]["name"] for feature in boundaries}
    areas = []
    for row in csv_rows("medical_bus_areas.csv"):
        code = row["abs_lga_code_2025"]
        if lga_by_code.get(code) != row["abs_lga_name"]:
            raise ValueError(f"Unexpected council name or missing boundary for {code}.")
        areas.append({"code": code, "name": row["area"], "absName": row["abs_lga_name"]})

    return {
        "annual": annual,
        "areas": areas,
        "boundaries": boundaries,
        "service": json.loads((DATA / "medical_bus_service.json").read_text(encoding="utf-8")),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--standalone", type=Path, help="Write a single HTML file for offline viewing.")
    args = parser.parse_args()
    payload = json.dumps(dashboard_data(), ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    data_script = f"window.GETTING_TO_CARE = {payload};\n"
    (DOCS / "dashboard-data.js").write_text(data_script, encoding="utf-8")

    if args.standalone:
        index = (DOCS / "index.html").read_text(encoding="utf-8")
        styles = (DOCS / "dashboard.css").read_text(encoding="utf-8")
        script = (DOCS / "dashboard.js").read_text(encoding="utf-8")
        index = index.replace('<link rel="stylesheet" href="dashboard.css">', f"<style>\n{styles}</style>")
        index = index.replace('  <script src="dashboard-data.js" defer></script>\n', "")
        index = index.replace('  <script src="dashboard.js" defer></script>\n', "")
        index = index.replace("</body>", f"<script>\n{data_script}{script}\n</script>\n</body>")
        args.standalone.parent.mkdir(parents=True, exist_ok=True)
        args.standalone.write_text(index, encoding="utf-8")


if __name__ == "__main__":
    main()
