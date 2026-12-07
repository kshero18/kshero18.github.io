# Getting to Care

An independent portfolio project by Shiro Kalale Shrinivas Ksheeraja. The project explores how Tailem Bend Community Centre supports regional South Australians with transport and how someone can find the provider’s Medical Bus information.

## Why I built this

Working on the SAcommunity website rebuild as a volunteer got me thinking about which details people need to actually use a service. I wanted to follow that question into healthcare. If you can’t drive to an appointment in a regional town, how do you find a transport service that could help?

An Infoxchange webinar about the not-for-profit sector gave me a question I could apply here. **Good enough to answer what?** Annual reports can tell me how much support a charity delivered. Finding a ride takes information about service areas and booking. I built a view for each question using published sources.

## What the analysis shows

- In **2025–26**, the centre reported **3,388 one-way trips**, **479 clients served** and **3,648 transport volunteer hours**. The trips include medical and other purposes. [Annual report 2025–26, PDF page 13](https://www.tbcc.org.au/wp-content/uploads/2026/08/Annual-Report-2025-2026.pdf#page=13)
- The program reported **851 more trips** than in 2024–25 and expanded into the Riverland and Limestone Coast. The change in total trips describes the expanded program. [Annual report 2024–25, PDF page 16](https://www.tbcc.org.au/wp-content/uploads/2025/09/Annual-Report-2024-2025-Web-Version-Compressed-v1.pdf#page=16) · [Annual report 2025–26, PDF page 13](https://www.tbcc.org.au/wp-content/uploads/2026/08/Annual-Report-2025-2026.pdf#page=13)
- The dedicated Medical Bus recorded **852 one-way trips** in 2023–24. The two subsequent reports give overall program counts and the tables leave the dedicated Bus counts blank. [Annual report 2023–24, PDF page 16](https://www.tbcc.org.au/wp-content/uploads/2024/09/Annual-Report-2023-2024_compressed.pdf#page=16)

## Open the report

| Version | Open |
| --- | --- |
| Interactive browser report | Open `docs/index.html`. The folder is ready to serve with GitHub Pages. |
| Editable Power BI project | Extract the full archive and open `power-bi/Getting to Care.pbip` in Power BI Desktop on Windows. Keep the `.Report` and `.SemanticModel` folders beside it and refresh to load the embedded data if prompted. |
| Source data | The `data/` folder has the annual figures, listed service areas, booking information and map geometry. |

The Power BI project uses Microsoft’s enhanced report format with an imported semantic model. Every table is embedded in its Power Query partition so the report opens without machine-specific file paths. The browser report works locally. [Power BI Desktop project documentation](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)

## Data sources and methods

| Data | Grain and origin |
| --- | --- |
| `annual_transport.csv` | One row per financial year from 2019–20 to 2025–26. Source URLs and PDF page references are in the table. [Tailem Bend Community Centre annual reports](https://www.tbcc.org.au/about/annual-reports/) |
| `medical_bus_areas.csv` | One row per listed council area. The listed names are matched to the ABS LGA codes. [Medical Bus service information](https://www.tbcc.org.au/ctsa-rmc/medical-transport/) |
| `medical_bus_service.json` | A snapshot of the provider’s publicly listed booking information, checked 8 December 2026. [Medical Bus service information](https://www.tbcc.org.au/ctsa-rmc/medical-transport/) |
| `sa_lga_boundaries.geojson` | Generalised 2025 ABS Local Government Area boundaries around the map’s region. Adapted from the Australian Bureau of Statistics under CC BY 4.0. [Boundary dataset](https://geo.abs.gov.au/arcgis/rest/services/ASGS2025/LGA/FeatureServer/1) · [ABS licence](https://www.abs.gov.au/website-privacy-copyright-and-disclaimer) |

The data contain transcribed aggregate transport figures and preserve the year, program, metric and source page. Blank cells indicate unavailable figures in the cited report sections. The earlier reports use service outputs and later reports describe one-way trips. Each chart labels its measure, and the notes identify the expanded 2025–26 program. Medical Bus volumes are part of program activity and are displayed in their own chart.

The published figures describe service reach. Measuring appointment attendance, reduced missed appointments or health outcomes would require different data. The shaded map represents the council areas the provider lists. Pickup locations, fees and eligibility are confirmed through the provider.

## Rebuild from the included data

Run `python scripts/build_dashboard.py` to regenerate the browser data file. Run `python scripts/build_powerbi.py` to regenerate the report and model after data edits. Run `python scripts/build_map.py` with Matplotlib installed to regenerate the report map from the included boundaries.

## Interview version

> Working on the SAcommunity rebuild made me think about what details people need to actually use a service. I applied that to getting to healthcare in regional South Australia. I used Tailem Bend Community Centre’s public annual reports to show the scale of its transport program, then mapped the council areas listed for the Medical Bus. I wanted the project to answer two practical questions. What can the charity show about the support it provides, and where can someone find out about a ride?
