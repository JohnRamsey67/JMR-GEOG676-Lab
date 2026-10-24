import arcpy
import os
# File locations
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
"""
You can change the `workspace` path as your wish.
"""
arcpy.env.workspace = BASE_DIR
arcpy.env.overwriteOutput = True
"""
Here are some hints of what values the following variables should accept.
When running, the following code section will accept user input from terminal
Use `input()` method.

GDB_Folder = "***/Labs/Lab5"
GDB_Name = "Lab5.gdb"
Garage_CSV_File = "***/Labs/Lab5/garages.csv"
Garage_Layer_Name = "garages"
Campus_GDB = "***/Labs/Lab5/Campus.gdb"
Selected_Garage_Name = "Northside Parking Garage"
Buffer_Radius = "150 meter"
"""
### >>>>>> Add your code here
GDB_Folder = BASE_DIR
GDB_Name = "Lab5.gdb"
GDB_Full_Path = os.path.join(GDB_Folder, GDB_Name)
Garage_CSV_File = (
    r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab4\garages.csv"
)
Garage_Layer_Name = "garages"
Campus_GDB = (
    r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab4\Campus.gdb"
)
structures = os.path.join(Campus_GDB, "Structures")

# This follows the field name in the assignment.
Garage_Name_Field = "BldgName"
def main():
    # Check the input files and garage-name field
    if not os.path.isfile(Garage_CSV_File):
        print("ERROR: Cannot find the garage CSV:")
        print(Garage_CSV_File)
        return
    if not arcpy.Exists(structures):
        print("ERROR: Cannot find the Structures feature class:")
        print(structures)
        return
    field_names = [field.name for field in arcpy.ListFields(structures)]
    if Garage_Name_Field not in field_names:
        print(
            "ERROR: Structures does not contain the field "
            f"'{Garage_Name_Field}'."
        )
        print("Available fields:")
        print(", ".join(field_names))
        return
    ### <<<<<< End of your code here

    """
    In this section, you can re-use your codes from Lab4.

    """
    ### >>>>>> Add your code here
    # Get the two required user inputs
    print("Please input the following parameters:\n")
    Selected_Garage_Name = input("Garage name: ").strip()
    Buffer_Radius = input(
        "Buffer distance, including units "
        "(example: 150 Meters): "
    ).strip()
    if not Selected_Garage_Name or not Buffer_Radius:
        print("ERROR: Enter both a garage name and a buffer distance.")
        return
    # Check whether the requested garage exists
    field_sql = arcpy.AddFieldDelimiters(
        structures,
        Garage_Name_Field
    )
    # Escape apostrophes so names can be used in SQL.
    safe_garage_name = Selected_Garage_Name.replace("'", "''")

    where_clause = (
        f"{field_sql} = '{safe_garage_name}'"
    )
    shouldProceed = False
     ### <<<<<< End of your code here

    """
    Create a searchCursor.
    Select the garage with `where` or `SQL` clause using `arcpy.analysis.Select` method.
    Apply `Buffer` and `Clip` analysis on the selected feature.
    Use `arcpy.analysis.Buffer()` and `arcpy.analysis.Clip()`.
    """

    ### >>>>>> Add your code here
    #search surcor
    with arcpy.da.SearchCursor(
        structures,
        [Garage_Name_Field],
        where_clause=where_clause
    ) as cursor:
        for row in cursor:
            if row[0] == Selected_Garage_Name:
                shouldProceed = True
                break
    if not shouldProceed:
        print(
            f"ERROR: Could not find '{Selected_Garage_Name}' "
            f"in Structures using {Garage_Name_Field}."
        )
        available_names = set()
        with arcpy.da.SearchCursor(
            structures,
            [Garage_Name_Field]
        ) as cursor:
            for row in cursor:
                if row[0] is not None:
                    name = str(row[0]).strip()
                    if name:
                        available_names.add(name)
        garage_names = sorted(
            name for name in available_names
            if "garage" in name.lower()
        )
        if garage_names:
            print("\nGarage names found in this dataset:")
            for name in garage_names:
                print(f"  {name}")
        else:
            print("\nNo names containing 'garage' were found.")
            print("We need to check the garage-name field or dataset.")
        return
    
    # Create the output geodatabase
    if not arcpy.Exists(GDB_Full_Path):
        arcpy.management.CreateFileGDB(
            GDB_Folder,
            GDB_Name
        )

    # Import the CSV, adapting the Lab 4 code
    garages = arcpy.management.MakeXYEventLayer(
        Garage_CSV_File,
        "X",
        "Y",
        Garage_Layer_Name
    )
    arcpy.FeatureClassToGeodatabase_conversion(
        garages,
        GDB_Full_Path
    )

    # Select the requested garage from Structures
    selected_garage_layer_name = os.path.join(
        GDB_Full_Path,
        "garage_selected"
    )
    arcpy.analysis.Select(
        structures,
        selected_garage_layer_name,
        where_clause
    )

    # Buffer the selected building and garage
   
    garage_buffer = os.path.join(
        GDB_Full_Path,
        "building_buffed"
    )
    arcpy.analysis.Buffer(
        selected_garage_layer_name,
        garage_buffer,
        Buffer_Radius
    )
    ### <<<<<< End of your code here

    """
    In this section, you can re-use your codes from Lab4.

    """
    ### >>>>>> Add your code here
    #clip
    clipped_structures = os.path.join(
        GDB_Full_Path,
        "structures_clipped"
    )
    arcpy.analysis.Clip(
        structures,
        garage_buffer,
        clipped_structures
    )
    print("\nSUCCESS: Garage selection, buffer, and clip completed.")
    print(f"Garage: {Selected_Garage_Name}")
    print(f"Buffer distance: {Buffer_Radius}")
    print(f"Output geodatabase: {GDB_Full_Path}")
    print(f"Clipped output: {clipped_structures}")
    ### <<<<<< End of your code here

#i got a few error when running this. here is the try and except block i used to debug        
if __name__ == "__main__":
    try:
        main()
    except arcpy.ExecuteError:
        print("\nARCGIS ERROR:")
        print(arcpy.GetMessages(2))
    except Exception as error:
        print(f"\nERROR: {error}")

#Sources: Search cursor had me a little confused in this lab. Here is the source I used for help with this: https://pro.arcgis.com/en/pro-app/3.6/arcpy/data-access/searchcursor-class.htm 
#For handling the escape apostaphes, this was originally causing me errors: https://stackoverflow.com/questions/3151146/replace-the-single-quote-character-from-a-string 
#Note: I accidentally saved changes to the template while testing the program in the Python command prompt. I reopened the file and corrected the code. The submitted screenshots
#show the program running successfully and the results in ArcGIS Pro.