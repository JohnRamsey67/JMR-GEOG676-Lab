# -*- coding: utf-8 -*-

import arcpy
import os

class Toolbox(object):
    def __init__(self):
        """Define the toolbox (the name of the toolbox is the name of the
        .pyt file)."""
        self.label = "Lab5_Toolbox"
        self.alias = "Lab5_Toolbox"

        # List of tool classes associated with this toolbox
        self.tools = [GarageBufferClipTool]


class GarageBufferClipTool(object):
    def __init__(self):
        """Define the tool (tool name is the name of the class)."""
        self.label = "Garage Buffer and Clip"
        self.description = "Select a garage, buffer it, and clip campus structures."
        self.canRunInBackground = False

    def getParameterInfo(self):
        """Define parameter definitions"""
        param_GDB_folder = arcpy.Parameter(
            displayName="GDB Folder",
            name="gdbfolder",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_GDB_Name = arcpy.Parameter(
            displayName="GDB Name",
            name="gdbname",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Garage_CSV_File = arcpy.Parameter(
            displayName="Garage CSV File",
            name="garagecsvfile",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Garage_Layer_Name = arcpy.Parameter(
            displayName="Garage Layer Name",
            name="garagelayername",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Campus_GDB = arcpy.Parameter(
            displayName="Campus GDB",
            name="campusgdb",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Selected_Garage_Name = arcpy.Parameter(
            displayName="Selected Garage Name",
            name="selectedgaragename",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        param_Buffer_Radius = arcpy.Parameter(
            displayName="Buffer Radius",
            name="bufferradius",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )

        param_GDB_folder.value = r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab5"
        param_GDB_Name.value = "Lab5_Toolbox.gdb"
        param_Garage_CSV_File.value = r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab4\garages.csv"
        param_Garage_Layer_Name.value = "garages"
        param_Campus_GDB.value = r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab4\Campus.gdb"
        param_Selected_Garage_Name.value = "Northside Parking Garage"
        param_Buffer_Radius.value = "150 Meters"

        params = [
            param_GDB_folder,
            param_GDB_Name,
            param_Garage_CSV_File,
            param_Garage_Layer_Name,
            param_Campus_GDB,
            param_Selected_Garage_Name,
            param_Buffer_Radius
            ]
        return params

    def isLicensed(self):
        """Set whether tool is licensed to execute."""
        return True

    def updateParameters(self, parameters):
        """Modify the values and properties of parameters before internal
        validation is performed.  This method is called whenever a parameter
        has been changed."""
        return

    def updateMessages(self, parameters):
        """Modify the messages created by internal validation for each tool
        parameter.  This method is called after internal validation."""
        return

    def execute(self, parameters, messages):
        """The source code of the tool."""
        #query user input
        GDB_Folder = parameters[0].valueAsText
        GDB_Name = parameters[1].valueAsText.strip()
        Garage_CSV_File = parameters[2].valueAsText
        Garage_Layer_Name = parameters[3].valueAsText.strip()
        Campus_GDB = parameters[4].valueAsText
        Selected_Garage_Name = parameters[5].valueAsText.strip()
        Buffer_Radius = parameters[6].valueAsText.strip()

        arcpy.env.overwriteOutput = True

        arcpy.AddMessage("User Input:")
        arcpy.AddMessage("GDBFolder:" + GDB_Folder)
        arcpy.AddMessage("GDB_Name: " + GDB_Name)
        arcpy.AddMessage("Garage_CSV_File" + Garage_CSV_File)
        arcpy.AddMessage("Garage_layer_Name: " + Garage_Layer_Name)
        arcpy.AddMessage("Campus_GDB: " + Campus_GDB)
        arcpy.AddMessage("Selected_Garage_Name: " + Selected_Garage_Name)
        arcpy.AddMessage("Buffer_Radius: " + Buffer_Radius)

        if not os.path.isdir(GDB_Folder):
            arcpy.AddError("The GDB folder does not exist.")
            raise arcpy.ExecuteError

        if not os.path.isfile(Garage_CSV_File):
            arcpy.AddError("The garage CSV file was not found.")
            raise arcpy.ExecuteError

        if not arcpy.Exists(os.path.join(Campus_GDB, "Structures")):
            arcpy.AddError("Structures was not found in the campus geodatabase.")
            raise arcpy.ExecuteError

        #create gdb
        if not GDB_Name.lower().endswith(".gdb"):
            GDB_Name += ".gdb"

        GDB_Full_Path = os.path.join(GDB_Folder, GDB_Name)

        if not arcpy.Exists(GDB_Full_Path):
            arcpy.management.CreateFileGDB(GDB_Folder, GDB_Name)

        #import garage csv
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

        #search surcor
        structures = Campus_GDB + "/Structures"

        if "BldgName" not in [field.name for field in arcpy.ListFields(structures)]:
            arcpy.AddError("Structures does not contain the BldgName field.")
            raise arcpy.ExecuteError

        field_sql = arcpy.AddFieldDelimiters(structures, "BldgName")
        safe_name = Selected_Garage_Name.replace("'", "''")
        where_clause = "%s = '%s'" % (field_sql, safe_name)

        shouldProceed = False

        with arcpy.da.SearchCursor(
            structures,
            ["BldgName"],
            where_clause=where_clause
        ) as cursor:
            for row in cursor:
                if row[0] == Selected_Garage_Name:
                    shouldProceed = True
                    break

        if shouldProceed == True:
            #select garage as feature layer
            selected_garage_layer_name = os.path.join(
                GDB_Full_Path,
                "garage_selected"
            )
            garage_feature = arcpy.analysis.Select(
                structures,
                selected_garage_layer_name,
                where_clause
            )

            # Buffer the selected building
            garage_buff_name = "/building_buffed"
            arcpy.analysis.Buffer(
                garage_feature,
                GDB_Full_Path + garage_buff_name,
                Buffer_Radius
            )

            #clip
            arcpy.analysis.Clip(
                structures,
                GDB_Full_Path + garage_buff_name,
                os.path.join(GDB_Full_Path, "structures_clipped")
            )
            arcpy.AddMessage("Success")
            arcpy.AddMessage("Output geodatabase: " + GDB_Full_Path)
        else:
            arcpy.AddError("Seems we couldn't find the building name you entered")
            raise arcpy.ExecuteError

        return