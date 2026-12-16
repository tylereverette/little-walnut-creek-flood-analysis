"""
Little Walnut Creek watershed, version 2: storm drain bottleneck count.

Run in an ArcGIS Pro notebook, in the same project, after lwc_flood_analysis.py.
It uses these outputs from version 1 in the project's default geodatabase:
LWC_Pipes_Clipped, LWC_Floodplain_Clipped, Little_Walnut_Creek_Boundary,
LWC_DEM_Clipped, and LWC_Flow_Accumulation.

A bottleneck pipe is an active storm pipe, 15 to 24 inches across, that touches
the 100-year floodplain and lies within 50 feet of a high-runoff path.

Main outputs (in the default geodatabase): Pipes_Active_SP, Floodplain_SP,
Boundary_SP, Runoff_Lines_SP, and Bottleneck_Pipes_Final.
"""

import arcpy
import numpy as np
import pandas as pd
from arcpy.sa import Raster, Con, Fill, FlowDirection, StreamToFeature

arcpy.env.overwriteOutput = True
arcpy.env.addOutputsToMap = False   # keep working layers off the map; add the results from the Catalog pane
arcpy.CheckOutExtension("Spatial")
aprx = arcpy.mp.ArcGISProject("CURRENT")
arcpy.env.workspace = aprx.defaultGeodatabase

# Settings
SR = arcpy.SpatialReference(2277)             # NAD 1983 StatePlane Texas Central (US feet)
DATUM_SHIFT = "WGS_1984_(ITRF00)_To_NAD_1983" # City layers are WGS 1984; State Plane is NAD 1983
RUNOFF_CELLS = 500                            # flow accumulation threshold (about 11 acres)
SIZE_SQL = "width >= 15 AND width <= 24"      # pipe sizes are in inches
DISTANCE_FT = 50                              # distance from a pipe to a high-runoff path
DISTANCES_TO_TEST = [25, 50, 100]             # sensitivity check


def count(layer):
    """Number of features in a layer (only the selected ones, if any are selected)."""
    return int(arcpy.management.GetCount(layer)[0])


def load(fc):
    """Read pipe size, build year, owner, and length into a pandas table. 0 means unknown."""
    fields = ["width", "year_built", "ownership", "SHAPE@LENGTH"]
    df = pd.DataFrame(list(arcpy.da.SearchCursor(fc, fields)),
                      columns=["width", "year_built", "ownership", "length_ft"])
    df[["width", "year_built"]] = df[["width", "year_built"]].replace(0, np.nan)
    return df


# 1. Turn high-runoff cells into lines.
#    Built in the DEM's own coordinate system; lines are projected afterward,
#    because projecting a raster resamples its cells and can break flow paths.
high_runoff = Con(Raster("LWC_Flow_Accumulation") > RUNOFF_CELLS, 1)
flow_dir = FlowDirection(Fill("LWC_DEM_Clipped"))
StreamToFeature(high_runoff, flow_dir, "Runoff_Lines_GCS", "SIMPLIFY")

# 2. Keep only pipes in service, then project everything to State Plane (feet).
arcpy.conversion.ExportFeatures("LWC_Pipes_Clipped", "Pipes_Active_GCS",
                                where_clause="status = 'ACTIVE'")
arcpy.management.Project("Pipes_Active_GCS", "Pipes_Active_SP", SR, DATUM_SHIFT)
arcpy.management.Project("LWC_Floodplain_Clipped", "Floodplain_SP", SR, DATUM_SHIFT)
arcpy.management.Project("Little_Walnut_Creek_Boundary", "Boundary_SP", SR, DATUM_SHIFT)
arcpy.management.Project("Runoff_Lines_GCS", "Runoff_Lines_SP", SR)

# Check: the planar area in State Plane should match version 1's geodesic area (11.44 sq mi).
sq_ft = sum(row[0] for row in arcpy.da.SearchCursor("Boundary_SP", ["SHAPE@AREA"]))
print(f"Watershed area (State Plane): {sq_ft / 5280**2:.2f} sq mi")
runoff_ft = sum(row[0] for row in arcpy.da.SearchCursor("Runoff_Lines_SP", ["SHAPE@LENGTH"]))
print(f"High-runoff paths: {runoff_ft / 5280:.1f} miles")
print()

# 3. The bottleneck funnel.
arcpy.management.MakeFeatureLayer("Pipes_Active_SP", "pipes_lyr")


def select_bottlenecks(dist_ft):
    """Select bottleneck pipes in pipes_lyr. Returns the count after each step."""
    arcpy.management.SelectLayerByLocation("pipes_lyr", "INTERSECT", "Floodplain_SP")
    in_floodplain = count("pipes_lyr")
    arcpy.management.SelectLayerByLocation("pipes_lyr", "WITHIN_A_DISTANCE", "Runoff_Lines_SP",
                                           f"{dist_ft} Feet", "SUBSET_SELECTION")
    near_runoff = count("pipes_lyr")
    arcpy.management.SelectLayerByAttribute("pipes_lyr", "SUBSET_SELECTION", SIZE_SQL)
    return in_floodplain, near_runoff, count("pipes_lyr")


total_active = count("pipes_lyr")

# Sensitivity check: how much does the distance choice change the count?
for dist in DISTANCES_TO_TEST:
    print(f"{dist} ft: {select_bottlenecks(dist)[2]} bottleneck pipes")
print()

# Final run at the chosen distance; the selection is then saved as its own layer.
in_floodplain, near_runoff, final = select_bottlenecks(DISTANCE_FT)
arcpy.conversion.ExportFeatures("pipes_lyr", "Bottleneck_Pipes_Final")
arcpy.management.SelectLayerByAttribute("pipes_lyr", "CLEAR_SELECTION")

print("Active pipes:", total_active)
print("...touching the floodplain:", in_floodplain)
print(f"...and within {DISTANCE_FT} ft of a high-runoff path:", near_runoff)
print("...and 15 to 24 inches:", final)
print()

# 4. Summaries with pandas.
all_active = load("Pipes_Active_SP")
bott = load("Bottleneck_Pipes_Final")

for name, df in [("All active", all_active), ("Bottleneck", bott)]:
    known = df["year_built"].dropna()
    print(f"{name}: median year {known.median():.0f}, "
          f"{(known < 1990).mean():.0%} built before 1990, "
          f"{df['year_built'].isna().sum()} unknown")
print()

print("Bottleneck pipe length:", round(bott["length_ft"].sum() / 5280, 1), "miles")
print(bott["width"].value_counts().sort_index())
print(bott["ownership"].value_counts())
print()

# 5. Top tier: bottleneck pipes in the 25-year floodplain (4% chance of flooding each year).
arcpy.management.MakeFeatureLayer("Floodplain_SP", "fp25", "flood_zone LIKE '%25-Year%'")
arcpy.management.MakeFeatureLayer("Bottleneck_Pipes_Final", "bott_lyr")
arcpy.management.SelectLayerByLocation("bott_lyr", "INTERSECT", "fp25")
print("Bottleneck pipes in the 25-year floodplain:", count("bott_lyr"))
arcpy.management.SelectLayerByAttribute("bott_lyr", "CLEAR_SELECTION")
