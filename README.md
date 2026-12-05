# Little Walnut Creek Watershed: Urban Flash-Flood & Infrastructure Bottleneck Analysis

Automated geospatial workflow built in **ArcGIS Pro** and **Python (ArcPy)** to identify terrain, soil permeability, and municipal stormwater bottlenecks driving chronic flash flooding in the 11.44-square-mile Little Walnut Creek watershed in Austin, Texas.

## Key Quantitative Findings
* **Watershed Area:** 11.44 sq miles
* **High-Runoff Clay Soils (Hydrologic Soil Group D):** 93.0% of total basin area (Group B: 6.4%, Group C: 0.6%)
* **Topographic Gradient:** 0.0° across commercial terraces up to 31.7° along incised stream channels
* **Stormwater Infrastructure Analyzed:** 7,334 municipal storm drainage pipes and 15 combination inlets overlaid against the 100-year fully developed floodplain

## Spatial Analysis Maps

### 1. Topographic Slope Gradient
![Topographic Slope Map](Map1_LWC_Topographic_Slope.png)
*Derived from USGS 1/3 arc-second 3DEP elevation data, highlighting steep channel walls (7.2°–31.7°) that accelerate overland runoff into the central creek corridor.*

### 2. USDA SSURGO Hydrologic Soil Groups
![Hydrologic Soil Groups Map](Map2_LWC_Hydrologic_Soil_Groups.png)
*Programmatically joined tabular SSURGO soil attributes (`muaggatt.txt`) to map unit polygons, confirming 93.0% coverage by low-infiltration Group D clay soils.*

### 3. Modeled Runoff Paths & Stormwater Infrastructure
![Runoff and Infrastructure Map](Map3_LWC_Runoff_and_Infrastructure.png)
*D8 flow accumulation pathways (>500 contributing cells) overlaid onto municipal storm pipes, inlets, and the 100-year floodplain—pinpointing structural bottlenecks near Rutland Drive and Metric Boulevard.*

## Technical Skills Demonstrated
* **GIS & Spatial Analysis:** ArcGIS Pro, Spatial Analyst (Slope, Fill, Flow Direction, D8 Flow Accumulation), Cartographic Layout Design
* **Automation & Scripting:** Python, `arcpy` (`da.SearchCursor`, `management`, `analysis`, `conversion`), `os.walk` directory crawling, dynamic SQL attribute queries
* **Data Engineering:** Multi-source ETL (City of Austin Open Data Portal, USDA NRCS SSURGO tabular joins, USGS 3DEP rasters)
