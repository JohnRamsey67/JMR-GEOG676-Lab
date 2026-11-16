#These first 2 lines of code are importing the os and arcpy, the 2 modules required in Python for being able to do the processes required in the lab.
#Note: This is the toolbox.pyt file from lab 6 renamed to lab 7. None of the lab 6 code is in here. I chose the toolbox.pyt file so I can run the code directly in ArcGIS Pro.
#Process: I typed the code in Jupyter, as I prefer the interface, then pasted the code into visual studio toolbox file, and finally uploaded the toolbox to ArcGIS Pro and ran it.
import os
import arcpy

BASE_DIR = r"C:\Users\John\Desktop\Fall 2026 Classes\GIS Programming\Labs\Lab 7" #The 1 DEM layer and 4 LandSat layers (rasters) are here.
OUT_DIR = os.path.join(BASE_DIR, "Output") #Sending outputs to a seperate folder to keep inputs separated.

DEM_NAME = "n30_w097_1arc_v3.tif" #File name from DEM
LANDSAT_PREFIX = "LT05_L2SP_026039_20110803_20200820_02_T1_SR_" #File Names from LandSat
BLUE_NAME = LANDSAT_PREFIX + "B1.TIF" #Band 1 is Blue
GREEN_NAME = LANDSAT_PREFIX + "B2.TIF" #Band 2 is Green
RED_NAME = LANDSAT_PREFIX + "B3.TIF" #Band 3 is Red
NIR_NAME = LANDSAT_PREFIX + "B4.TIF" #Band 4 is Near Infrared

os.makedirs(OUT_DIR, exist_ok=True) #Code for output folder for above code to go into is here.
arcpy.env.overwriteOutput = True #Allows me to run the tool in one go.

def find_file(root, filename): #Function for for running through folder.
    for folder, subfolders, files in os.walk(root): #Subfolders inside folder
        if os.path.abspath(folder).lower().startswith(os.path.abspath(OUT_DIR).lower()): #Skip folder
            continue #Continues onwards
        for f in files: #Look for files in folder
            if f.lower() == filename.lower(): #Lowercase name of file
                return os.path.join(folder, f) #Return Statement
    raise FileNotFoundError(f"Could not find '{filename}' anywhere inside {root}") #Error


try: #Licenses, was erroring out before I realized the licenses was an issue. Sources for spatial, 3D, and CheckOutExtension code:
#https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-analyst/an-overview-of-the-spatial-analyst-toolbox.html 
#https://doc.esri.com/en/arcgis-pro/latest/tool-reference/3d-analyst/3d-analyst-toolbox-license.html
#https://doc.esri.com/en/arcgis-pro/latest/arcpy/functions/checkoutextension.html 
    arcpy.CheckOutExtension("Spatial")
    arcpy.CheckOutExtension("3D")

    #Find all the input files for DEM and LandSat. Sources: https://github.com/xjtang/GEOG-392-GIS-Programming/blob/main/Labs/Lab07/Lab07.md 
    dem_path = find_file(BASE_DIR, DEM_NAME) #DEM
    band_BLUE_path = find_file(BASE_DIR, BLUE_NAME) #Blue
    band_GREEN_path = find_file(BASE_DIR, GREEN_NAME) #Green
    band_RED_path = find_file(BASE_DIR, RED_NAME) #RED
    band_NIR_path = find_file(BASE_DIR, NIR_NAME) #NIR

    #HillShade and Slope from the DEM
    #Sources for Hillshade and Slope: https://doc.esri.com/en/arcgis-pro/latest/tool-reference/3d-analyst/hillshade.html?tabs=dialog
    #https://doc.esri.com/en/arcgis-pro/latest/help/analysis/raster-functions/slope-function.html

    hillshade_path = os.path.join(OUT_DIR, "hillshade.tif") #Hillshade
    slope_path = os.path.join(OUT_DIR, "slope.tif") #Slope
    #HillShade - using the lab's settings: azimuth 315, altitude 45. No shadows, and z factor of 1. Source: https://canvas.tamu.edu/courses/483772/assignments/3271628 Slide 16.
    arcpy.ddd.HillShade(
        dem_path,
        hillshade_path,
        315,
        45,
        "NO_SHADOWS",
        1
    )

    #Slope - in degrees (0 to 90), z factor of 1
    arcpy.ddd.Slope(
        dem_path,
        slope_path,
        "DEGREE",
        1
    )

    #RGB Comps from Landsat. Source: https://doc.esri.com/en/arcgis-pro/latest/tool-reference/data-management/composite-bands.html?tabs=dialog 
    composite_path = os.path.join(OUT_DIR, "compbands.tif")

    #Order matters for the formula. Source: https://github.com/xjtang/GEOG-392-GIS-Programming/blob/main/Labs/Lab07/Lab07.md 
    #Formula from source modified and used from lines 88 to 111 in the code: NDVI_ESRI = ((NIR - RED)/(NIR + RED))*100 + 100
    arcpy.management.CompositeBands(
        f"{band_RED_path};{band_GREEN_path};{band_BLUE_path}", #NIR is not used here.
        composite_path
    )

    #ESRI NDVI. Raster Bands Source: #Other Source: https://doc.esri.com/en/arcgis-pro/latest/arcpy/classes/raster-object.html 
    band_RED = arcpy.sa.Float(arcpy.sa.Raster(band_RED_path))
    band_NIR = arcpy.sa.Float(arcpy.sa.Raster(band_NIR_path)) #NIR
    band_NDVI = ((band_NIR - band_RED) / (band_NIR + band_RED)) * 100 + 100 #NIR is used here. Full formula from above source (GitHub) used here.

    ndvi_path = os.path.join(OUT_DIR, "ndvi_esri.tif")
    band_NDVI.save(ndvi_path) #Save ESRI NDVI

    #Add all LandSat layers to the map (contents pane), although dragging and dropping is also doable without this.
    try:
        aprx = arcpy.mp.ArcGISProject("CURRENT")
        active_map = aprx.activeMap #My map in ArcGIS Pro
        for out_raster in [hillshade_path, slope_path, composite_path, ndvi_path]: #LandSat Layers
            active_map.addDataFromPath(out_raster)
    except Exception as map_err: #Try and except error for error the first time I ran the code in ArcGIS Pro using the toolbox.
        pass #Source: https://stackoverflow.com/questions/13886168/how-to-use-pass-statement 

except Exception as e: #Try and Except methods for issues I was experiencing.
    arcpy.AddError("Lab 07 script failed: " + str(e))
    raise

finally: #For above license issues mentioned in above comment. Source: https://stackoverflow.com/questions/11551996/why-do-we-need-the-finally-clause-in-python-if-we-can-just-write-code-after 
    arcpy.CheckInExtension("Spatial")
    arcpy.CheckInExtension("3D")