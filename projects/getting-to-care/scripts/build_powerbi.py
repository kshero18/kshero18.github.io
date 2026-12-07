"""Build the editable Power BI project from the public data snapshot."""

import json
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from build_dashboard import ROOT, dashboard_data


SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric"
PBI = ROOT / "power-bi"
NAME = "Getting to Care"
REPORT = PBI / f"{NAME}.Report"
MODEL = PBI / f"{NAME}.SemanticModel"
ACTIVITY = "Annual transport"
AREAS = "Medical Bus areas"
INK = "#152C28"
GREEN = "#146354"
MUTED = "#506660"
BG = "#F2F6F4"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def m_text(text):
    return '"' + text.replace("#(", "#(#)(").replace('"', '""').replace("\n", "#(lf)") + '"'


def m_value(value):
    if value is None:
        return "null"
    return m_text(value) if isinstance(value, str) else str(value)


def model_table(name, fields, rows, measures=()):
    columns = []
    for field, kind in fields:
        column = {"name": field, "dataType": kind, "sourceColumn": field, "summarizeBy": "none"}
        if kind == "int64":
            column["formatString"] = "#,0"
        if field == "Year ending":
            column["isHidden"] = True
        if field == "Financial year":
            column["sortByColumn"] = "Year ending"
        if field.endswith(" URL"):
            column["dataCategory"] = "WebUrl"
        columns.append(column)

    declarations = ', '.join(f'#{m_text(field)} = {"nullable number" if kind == "int64" else "text"}' for field, kind in fields)
    encoded_rows = ["        {" + ", ".join(map(m_value, row)) + "}" for row in rows]
    source = ["let", f"    Source = #table(type table [{declarations}], {{"]
    source += [line + ("," if index < len(encoded_rows) - 1 else "") for index, line in enumerate(encoded_rows)]
    source += ["    }),"]
    integer_columns = [f"{{{m_text(field)}, Int64.Type}}" for field, kind in fields if kind == "int64"]
    source += [f"    Typed = Table.TransformColumnTypes(Source, {{{', '.join(integer_columns)}}})", "in", "    Typed"]
    return {
        "name": name,
        "columns": columns,
        "measures": [{"name": label, "expression": expression, "formatString": "#,0"} for label, expression in measures],
        "partitions": [{"name": name, "mode": "import", "source": {"type": "m", "expression": source}}],
    }


def latest_measure(numerator):
    return (
        f"VAR LastYear = MAXX(ALL('{ACTIVITY}'), '{ACTIVITY}'[Year ending])\n"
        f"RETURN CALCULATE(SUM('{ACTIVITY}'[{numerator}]), "
        f"REMOVEFILTERS('{ACTIVITY}'), '{ACTIVITY}'[Year ending] = LastYear)"
    )


def build_model(data):
    activity_fields = [
        ("Financial year", "string"), ("Year ending", "int64"), ("Program name", "string"),
        ("Community trips", "int64"), ("Medical Bus trips", "int64"), ("Clients", "int64"),
        ("Volunteer hours", "int64"), ("Annual report URL", "string"),
        ("PDF pages", "string"), ("Reporting note", "string"),
    ]
    activity_rows = [
        (row["year"].replace("-", "–"), row["endYear"], row["program"], row["trips"], row["medicalTrips"],
         row["clients"], row["hours"], row["source"], row["pages"], row["note"])
        for row in data["annual"]
    ]
    measures = [
        ("Community transport trips", f"SUM('{ACTIVITY}'[Community trips])"),
        ("Medical Bus trip count", f"SUM('{ACTIVITY}'[Medical Bus trips])"),
        ("Latest trips", latest_measure("Community trips")),
        ("Latest clients", latest_measure("Clients")),
        ("Latest volunteer hours", latest_measure("Volunteer hours")),
    ]
    area_fields = [("Council area", "string"), ("ABS LGA code", "string"), ("Provider information URL", "string")]
    area_rows = [(area["name"], area["code"], data["service"]["source"]) for area in data["areas"]]
    write_json(MODEL / "definition.pbism", {"version": "4.0", "settings": {}})
    write_json(MODEL / "model.bim", {
        "name": "Model", "compatibilityLevel": 1567,
        "model": {
            "culture": "en-AU", "sourceQueryCulture": "en-AU", "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "dataAccessOptions": {"returnErrorValuesAsNull": True},
            "tables": [model_table(ACTIVITY, activity_fields, activity_rows, measures), model_table(AREAS, area_fields, area_rows)],
            "annotations": [{"name": "PBI_QueryOrder", "value": json.dumps([ACTIVITY, AREAS])}],
        },
    })


def literal(value):
    return {"expr": {"Literal": {"Value": value}}}


def fill(colour):
    return {"solid": {"color": literal(f"'{colour}'")}}


def field(table, property_name, kind="Column"):
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": property_name}}


def projection(table, property_name, kind="Column"):
    return {"field": field(table, property_name, kind), "queryRef": f"{table}.{property_name}", "nativeQueryRef": property_name}


def visual(page, label, position, visual_definition, background=False):
    name = uuid5(NAMESPACE_URL, f"getting-to-care/{page}/{label}").hex[:20]
    x, y, width, height = position
    visual_definition.setdefault("visualContainerObjects", {}).update({
        "title": [{"properties": {"show": literal("false")}}],
        "background": [{"properties": {"show": literal("true" if background else "false"), "color": fill("#FFFFFF"), "transparency": literal("0D")}}],
    })
    write_json(REPORT / "definition" / "pages" / page / "visuals" / name / "visual.json", {
        "$schema": f"{SCHEMAS}/item/report/definition/visualContainer/2.7.0/schema.json", "name": name,
        "position": {"x": x, "y": y, "z": 0, "width": width, "height": height},
        "visual": visual_definition,
    })


def textbox(page, label, position, text, size=13, colour=INK, bold=False, url=None):
    runs = []
    for line in text.split("\n"):
        style = {"fontFamily": "Segoe UI", "fontSize": f"{size}pt", "color": colour}
        if bold:
            style["fontWeight"] = "bold"
        run = {"value": line, "textStyle": style}
        if url:
            run["url"] = url
        runs.append({"textRuns": [run]})
    visual(page, label, position, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": runs}}]}})


def chart(page, label, position, measure, colour):
    category = projection(ACTIVITY, "Financial year")
    category["active"] = True
    visual(page, label, position, {
        "visualType": "columnChart",
        "query": {
            "queryState": {"Category": {"projections": [category]}, "Y": {"projections": [projection(ACTIVITY, measure, "Measure")]}},
            "sortDefinition": {"sort": [{"field": field(ACTIVITY, "Financial year"), "direction": "Ascending"}]},
        },
        "objects": {"dataPoint": [{"properties": {"defaultColor": fill(colour)}}]},
        "drillFilterOtherVisuals": False,
    }, background=True)


def card(page, label, position, measure):
    visual(page, label, position, {
        "visualType": "card", "query": {"queryState": {"Values": {"projections": [projection(ACTIVITY, measure, "Measure")]}}},
        "objects": {
            "labels": [{"properties": {"color": fill(GREEN), "fontSize": literal("30D"), "labelDisplayUnits": literal("0D")}}],
            "categoryLabels": [{"properties": {"show": literal("false")}}],
        },
    }, background=True)


def build_report(data):
    write_json(PBI / f"{NAME}.pbip", {
        "$schema": f"{SCHEMAS}/pbip/pbipProperties/1.0.0/schema.json", "version": "1.0",
        "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })
    write_json(REPORT / "definition.pbir", {
        "$schema": f"{SCHEMAS}/item/report/definitionProperties/2.0.0/schema.json", "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
    })
    write_json(REPORT / "definition" / "version.json", {"$schema": f"{SCHEMAS}/item/report/definition/versionMetadata/1.0.0/schema.json", "version": "2.0.0"})
    theme_name = "GettingToCare.json"
    write_json(REPORT / "StaticResources" / "RegisteredResources" / theme_name, {
        "name": "Getting to Care", "dataColors": [GREEN, "#4B9E85", "#ADCDC1", "#73595B"],
        "foreground": INK, "background": BG, "tableAccent": GREEN,
    })
    write_json(REPORT / "definition" / "report.json", {
        "$schema": f"{SCHEMAS}/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {"customTheme": {
            "name": theme_name, "type": "RegisteredResources",
            "reportVersionAtImport": {"visual": "2.7.0", "report": "3.0.0", "page": "2.0.0"},
        }},
        "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [
            {"name": theme_name, "path": theme_name, "type": "CustomTheme"},
            {"name": "service-areas.png", "path": "service-areas.png", "type": "Image"},
        ]}],
        "settings": {"exportDataMode": "AllowSummarized", "useEnhancedTooltips": True},
    })
    page_names = ["Community impact", "Finding a ride"]
    impact, ride = [uuid5(NAMESPACE_URL, f"getting-to-care/{name}").hex[:20] for name in page_names]
    write_json(REPORT / "definition" / "pages" / "pages.json", {
        "$schema": f"{SCHEMAS}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [impact, ride], "activePageName": impact,
    })
    for page_id, display_name in zip((impact, ride), page_names):
        write_json(REPORT / "definition" / "pages" / page_id / "page.json", {
            "$schema": f"{SCHEMAS}/item/report/definition/page/2.0.0/schema.json",
            "name": page_id, "displayName": display_name, "displayOption": "FitToPage", "width": 1280, "height": 760,
            "objects": {"background": [{"properties": {"color": fill(BG), "transparency": literal("0D")}}]},
        })

    latest = data["annual"][-1]
    year_label = latest["year"].replace("-", "–")
    textbox(impact, "title", (24, 12, 1216, 55), "Getting to care in regional South Australia", 29, bold=True)
    textbox(impact, "subtitle", (24, 69, 1216, 36), f"Tailem Bend Community Centre   |   Reported activity in {year_label}", 15, MUTED)
    for x, label, measure in [(24, "Community transport trips", "Latest trips"), (443, "Clients served", "Latest clients"), (862, "Volunteer hours", "Latest volunteer hours")]:
        textbox(impact, label, (x, 112, 394, 32), label, 14, bold=True)
        card(impact, measure, (x, 144, 394, 101), measure)
    textbox(impact, "trips title", (24, 261, 596, 37), "Community transport trips by financial year", 16, bold=True)
    textbox(impact, "bus title", (651, 261, 605, 37), "Medical Bus trips where reported", 16, bold=True)
    chart(impact, "trip chart", (24, 301, 605, 291), "Community transport trips", GREEN)
    chart(impact, "bus chart", (651, 301, 605, 291), "Medical Bus trip count", "#4B9E85")
    textbox(impact, "annual notes", (24, 605, 1232, 75),
            "Community transport includes medical and other journeys. Early reports describe trips as service outputs.\n"
            "The program expanded into the Riverland and Limestone Coast in 2025–26. Medical Bus counts are shown only where separately reported.", 13, MUTED)
    textbox(impact, "annual reports", (24, 687, 1232, 52), "Tailem Bend Community Centre annual reports", 13, GREEN,
            url="https://www.tbcc.org.au/about/annual-reports/")

    service = data["service"]
    textbox(ride, "title", (24, 13, 1232, 55), "Finding a ride to care", 29, bold=True)
    textbox(ride, "subtitle", (24, 72, 1232, 36), "The Medical Bus and its six listed council areas", 15, MUTED)
    visual(ride, "map", (24, 115, 734, 538), {
        "visualType": "image", "objects": {"general": [{"properties": {
            "imageUrl": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1, "ItemName": "service-areas.png"}}},
        }}]},
    }, background=True)
    textbox(ride, "area table title", (786, 115, 470, 39), "Listed council areas", 16, bold=True)
    visual(ride, "area table", (786, 154, 470, 218), {
        "visualType": "tableEx", "query": {"queryState": {"Values": {"projections": [projection(AREAS, "Council area")]}}},
    }, background=True)
    textbox(ride, "booking title", (786, 398, 470, 44), "Booking information", 16, bold=True)
    textbox(ride, "booking details", (786, 444, 470, 133),
            f"{service['route']}\n{service['hours']}\n{service['notice']}\n{service['phone']}", 13, MUTED)
    textbox(ride, "booking link", (786, 584, 470, 49), "Check official booking and eligibility details", 13, GREEN, url=service["source"])
    textbox(ride, "map attribution", (24, 677, 1232, 54),
            "Shaded council areas are listed by Tailem Bend Community Centre. Boundaries based on ABS ASGS 2025, CC BY 4.0.", 12, MUTED)


if __name__ == "__main__":
    data = dashboard_data()
    build_model(data)
    build_report(data)
