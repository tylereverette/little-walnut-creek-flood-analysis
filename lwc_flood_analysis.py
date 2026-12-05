import arcpy
import os
from arcpy.sa import Slope, Fill, FlowDirection, FlowAccumulation

# Environment setup
arcpy.env.overwriteOutput = True
arcpy.CheckOutExtension("Spatial")
aprx = arcpy.mp.ArcGISProject("CURRENT")
arcpy.env.workspace = aprx.defaultGeodatabase

base_folder = r"C:\Path\To\Your\Project_Data"
soil_tabular_folder = os.path.join(base_folder, r"wss_SSA_TX453_soildb_US_2003\TX453\tabular")

# 1. Locate raw shapefiles and DEM across nested directories
found_layers = {}
dem_path = None

for root, dirs, files in os.walk(base_folder):
    for file in files:
        full_path = os.path.join(root, file)
        if file.endswith(".shp"):
            if "Watershed Boundaries" in root:
                found_layers["Watersheds"] = full_path
            elif "Drainage Pipe" in root:
                found_layers["Pipes"] = full_path
            elif "Combo Inlet" in root:
                found_layers["Inlets"] = full_path
            elif "Floodplain" in root:
                found_layers["Floodplain"] = full_path
            elif "creeks_lines" in root:
                found_layers["Creeks"] = full_path
            elif "soilmu_a_" in file:
                found_layers["Soils"] = full_path
        elif file.endswith(".tif"):
            dem_path = full_path

# 2. Extract Little Walnut Creek watershed boundary via SQL
lwc_boundary = "Little_Walnut_Creek_Boundary"
arcpy.analysis.Select(
    in_features=found_layers["Watersheds"],
    out_feature_class=lwc_boundary,
    where_clause="display_na LIKE '%Little Walnut%'"
)

# 3. Batch clip all vector layers and DEM raster to watershed boundary
for clean_name, raw_path in found_layers.items():
    if clean_name != "Watersheds":
        arcpy.analysis.Clip(
            in_features=raw_path,
            clip_features=lwc_boundary,
            out_feature_class=f"LWC_{clean_name}_Clipped"
        )

if dem_path:
    arcpy.management.Clip(
        in_raster=dem_path,
        rectangle="#",
        out_raster="LWC_DEM_Clipped",
        in_template_dataset=lwc_boundary,
        clipping_geometry="ClippingGeometry"
    )

# 4. Terrain conditioning, slope, and D8 flow accumulation
lwc_slope = Slope("LWC_DEM_Clipped", "DEGREE")
lwc_slope.save("LWC_Slope")

filled_dem = Fill("LWC_DEM_Clipped")
flow_dir = FlowDirection(filled_dem)
flow_acc = FlowAccumulation(flow_dir)
flow_acc.save("LWC_Flow_Accumulation")

# 5. Join USDA SSURGO Hydrologic Soil Groups (muaggatt.txt)
muaggatt_path = os.path.join(soil_tabular_folder, "muaggatt.txt")
arcpy.conversion.TableToTable(muaggatt_path, arcpy.env.workspace, "Soil_Attributes")

sample_mukey = [r[0] for r in arcpy.da.SearchCursor("LWC_Soils_Clipped", ["MUKEY"])][0]
match_field = None

for f in arcpy.ListFields("Soil_Attributes"):
    vals = [str(r[0]) for r in arcpy.da.SearchCursor("Soil_Attributes", [f.name])]
    if sample_mukey in vals:
        match_field = f.name
        break

arcpy.management.AddField("Soil_Attributes", "Join_Key", "TEXT", field_length=30)
arcpy.management.CalculateField("Soil_Attributes", "Join_Key", f"str(!{match_field}!)", "PYTHON3")

arcpy.management.JoinField(
    in_data="LWC_Soils_Clipped",
    in_field="MUKEY",
    join_table="Soil_Attributes",
    join_field="Join_Key",
    fields=["Field18"]
)
arcpy.management.AlterField("LWC_Soils_Clipped", "Field18", "Hydro_Group", "Hydrologic Soil Group")

# 6. Calculate geodesic watershed area, soil percentages, and infrastructure counts
ws_area = sum([r[0].getArea("GEODESIC", "SQUAREMILES") for r in arcpy.da.SearchCursor(lwc_boundary, ["SHAPE@"])])
print(f"Watershed Area: {ws_area:.2f} sq miles")

soil_areas = {}
for group, geom in arcpy.da.SearchCursor("LWC_Soils_Clipped", ["Hydro_Group", "SHAPE@"]):
    if group:
        soil_areas[group] = soil_areas.get(group, 0) + geom.getArea("GEODESIC", "SQUAREMILES")

total_soil = sum(soil_areas.values())
for grp, area in sorted(soil_areas.items()):
    print(f"Soil Group {grp}: {(area / total_soil) * 100:.1f}%")

pipe_count = int(arcpy.management.GetCount("LWC_Pipes_Clipped")[0])
inlet_count = int(arcpy.management.GetCount("LWC_Inlets_Clipped")[0])
print(f"Total Clipped Pipes: {pipe_count}")
print(f"Total Clipped Inlets: {inlet_count}")
