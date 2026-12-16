# Little Walnut Creek Watershed: Urban Flash-Flood & Infrastructure Bottleneck Analysis

Automated geospatial workflow built in **ArcGIS Pro** and **Python (ArcPy, pandas)** to identify terrain, soil permeability, and municipal stormwater bottlenecks driving chronic flash flooding in the 11.44-square-mile Little Walnut Creek watershed in Austin, Texas.

**Version 1** maps where steep slopes, clay soils, concentrated runoff, and storm pipes overlap. **Version 2** counts the specific storm pipes at those overlaps: **211 small, active pipes** in the 100-year floodplain near high-runoff paths.

## Key Quantitative Findings
* **Watershed Area:** 11.44 sq miles
* **High-Runoff Clay Soils (Hydrologic Soil Group D):** 93.0% of total basin area (Group B: 6.4%, Group C: 0.6%)
* **Topographic Gradient:** 0.0° across commercial terraces up to 31.7° along incised stream channels
* **Stormwater Infrastructure Analyzed:** 7,334 storm drainage pipe records (6,225 in service) and 15 combination inlets, overlaid against the 100-year fully developed floodplain
* **Bottleneck Pipes (Version 2):** 211 active pipes, 15 to 24 inches, totaling 2.8 miles (range 160 to 259, depending on the distance used)

## Spatial Analysis Maps

### 1. Topographic Slope Gradient
![Topographic Slope Map](Map1_LWC_Topographic_Slope.png)
*Derived from USGS 1/3 arc-second 3DEP elevation data, highlighting steep channel walls (7.2°–31.7°) that accelerate overland runoff into the central creek corridor.*

### 2. USDA SSURGO Hydrologic Soil Groups
![Hydrologic Soil Groups Map](Map2_LWC_Hydrologic_Soil_Groups.png)
*Programmatically joined tabular SSURGO soil attributes (`muaggatt.txt`) to map unit polygons, confirming 93.0% coverage by low-infiltration Group D clay soils.*

### 3. Modeled Runoff Paths & Stormwater Infrastructure
![Runoff and Infrastructure Map](Map3_LWC_Runoff_and_Infrastructure.png)
*D8 flow accumulation pathways (>500 contributing cells) overlaid onto municipal storm pipes, inlets, and the 100-year floodplain near Rutland Drive and Metric Boulevard.*

### 4. Bottleneck Pipes (Version 2)
![Bottleneck Pipes Map](Map4_LWC_Bottleneck_Pipes.png)
*211 active storm pipes, 15 to 24 inches, in the 100-year floodplain within 50 feet of a high-runoff path.*

## Version 2: Counting the Bottlenecks

### Method
1. **Kept only pipes in service.** 1,109 of the 7,334 pipe records are removed, inactive, under construction, never built, or slated for removal. Filtering on `status = 'ACTIVE'` leaves 6,225 pipes.
2. **Turned high-runoff cells into lines.** Cells with more than 500 upstream cells (about 11 acres of drainage area) were converted to 58.8 miles of runoff paths with Stream to Feature.
3. **Projected all layers** to NAD 1983 StatePlane Texas Central FIPS 4203 (US feet), the City of Austin's standard, so distances are measured in feet. Check: the projected watershed area (11.44 sq mi) matches the geodesic area from Version 1.
4. **Ran a three-step selection:** active pipes that touch the 100-year floodplain, that lie within 50 feet of a high-runoff path, and that are 15 to 24 inches across.

| Step | Pipes |
| --- | --- |
| Active pipes | 6,225 |
| Touching the 100-year floodplain | 759 |
| ...and within 50 ft of a high-runoff path | 572 |
| ...and 15 to 24 inches across | **211** |

### Results
* **211 bottleneck pipes,** about 3.4% of the active system and 2.8 miles of pipe. 183 are city-owned and 28 belong to other owners.
* **Sizes:** 101 at 18 inches, 73 at 24 inches, 24 at 21 inches, and 13 at 15 inches.
* **Older than the rest of the system:** median build year 1972, compared with 1986 for all active pipes. 86% were built before 1990, compared with 58% (pipes with a known build year).
* **Frequent flooding:** 170 of the 211 are also in the 25-year floodplain, which has about a 4% chance of flooding each year.
* **Location:** clusters along both creek branches, from near Metric Boulevard and Rutland Drive down to Mearns Meadow Boulevard, along West Rundberg Lane, and near North Lamar Boulevard.

### Sensitivity check
| Distance to a high-runoff path | Bottleneck pipes |
| --- | --- |
| 25 ft | 160 |
| **50 ft (used)** | **211** |
| 100 ft | 259 |

The count rises steadily with distance, with no sudden jump, so the result doesn't depend on one exact cutoff. 50 feet allows for the DEM's cell size (about 30 feet) plus some position error.

### Data decisions
* **Unknown values:** a size or build year of 0 means unknown. These were excluded from the statistics. 1,207 active pipes (19%) have no build year.
* **Pipes under 15 inches were excluded.** Of the 32 smaller pipes in the floodplain near runoff paths, 25 belong to owners other than the city and look like private site drains rather than city storm drains.
* **Floodplain layer:** the City of Austin's fully developed floodplain, based on NOAA Atlas 14 rainfall. It holds 100-year areas plus some 25-year areas and two FEMA Zone A areas, and no 500-year areas.

### Limitations
* **Many bottleneck pipes sit at the creek's edge** and are probably outfalls that empty into the creek. They can flood when high water in the creek backs up into them, not necessarily because they're too small for the runoff they carry.
* **This is a screening tool, not a hydraulic model.** It doesn't calculate pipe capacity, pipe slope, or rainfall intensity. A flagged pipe is a candidate for engineering review, not a confirmed failure point.
* **Runoff paths come from a 1/3 arc-second (about 10-meter) bare-earth DEM,** which doesn't capture curbs, gutters, or storm drain inlets.
* **Coordinate systems:** Version 1 kept layers in their native geographic coordinate systems (WGS 1984 and NAD 1983) and calculated areas geodesically. Version 2 projects everything to State Plane.

## Files
* `lwc_flood_analysis.py`: Version 1. Finds and clips the source data, builds slope and flow accumulation, joins SSURGO soil groups, and calculates areas and counts.
* `lwc_bottlenecks_v2.py`: Version 2. Filters to active pipes, builds runoff lines, projects to State Plane, runs the bottleneck selection and sensitivity check, and summarizes the results with pandas. Run it after Version 1, in the same ArcGIS Pro project.

## Data Sources
* City of Austin Open Data Portal: [Drainage Pipe](https://data.austintexas.gov/City-Infrastructure/Drainage-Pipe/d5s6-axa4/about_data), [Combo Inlet](https://data.austintexas.gov/City-Infrastructure/Combo-Inlet/4cn2-4rhg), [Greater Austin Fully Developed Floodplain](https://data.austintexas.gov/Public-Safety/Greater-Austin-Fully-Developed-Floodplain/2xn4-j3u2), [Creeks Lines](https://data.austintexas.gov/dataset/INLANDWATERS_creeks_lines/ak95-26gs), [Watershed Boundaries](https://data.austintexas.gov/Locations-and-Maps/Watershed-Boundaries/2829-xbvw/about_data)
* USDA NRCS [Web Soil Survey](https://websoilsurvey.nrcs.usda.gov/app/WebSoilSurvey.aspx) (SSURGO, Travis County)
* USGS [3D Elevation Program](https://apps.nationalmap.gov/downloader/) 1/3 arc-second DEM

## Technical Skills Demonstrated
* **GIS & Spatial Analysis:** ArcGIS Pro, Spatial Analyst (Slope, Fill, Flow Direction, D8 Flow Accumulation, Stream to Feature), map projections and datum transformations, spatial selection (Select Layer By Location), cartographic layout design
* **Automation & Scripting:** Python, `arcpy` (`da.SearchCursor`, `management`, `analysis`, `conversion`), `os.walk` directory crawling, reusable functions
* **Data Analysis:** pandas (filtering, missing-value handling, grouping, summary statistics), SQL `WHERE` clauses, sensitivity analysis
* **Data Engineering:** Multi-source ETL (City of Austin Open Data Portal, USDA NRCS SSURGO tabular joins, USGS 3DEP rasters), data quality checks on infrastructure records
