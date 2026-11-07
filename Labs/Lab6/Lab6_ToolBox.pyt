# -*- coding: utf-8 -*-

import arcpy
import time
#Instead of adding the file paths here and running the code in visual studio I added the toolbox directly into ArcGIS Pro and ran it there.
#Thus there is no file path here but is asked for when inputting parameters manually into the toolbox.

def progressorStart(progressorTime):
    # Increment the progressor and change the label; add message to the results pane
    arcpy.SetProgressorPosition(progressorTime['start'] + progressorTime['step'])
    arcpy.SetProgressorLabel("start to update render...")
    time.sleep(progressorTime['readTime']) #This line of code in all the progresser blocks allows me to get a screenshot of the progress bar.
    arcpy.AddMessage("start to update render...")
    return

def progressIncrement(progressorTime):
    # Increment the progressor and change the label; add message to the results pane
    arcpy.SetProgressorPosition(progressorTime['start'] + progressorTime['step'] +
                                 progressorTime['step'])
    arcpy.SetProgressorLabel("setting render...")
    time.sleep(progressorTime['readTime'])
    arcpy.AddMessage("setting render...")
    return

def progressorEnd(progressorTime):
    # Increment the progressor and change the label; add message to the results pane
    arcpy.SetProgressorPosition(progressorTime['max'])
    arcpy.SetProgressorLabel("saving project...")
    time.sleep(progressorTime['readTime'])
    arcpy.AddMessage("saving project...")
    return

class Toolbox(object):
    def __init__(self):
        """Define the toolbox (the name of the toolbox is the name of the
        .pyt file)."""
        self.label = "Toolbox"
        self.alias = "toolbox"

        # List of tool classes associated with this toolbox
        self.tools = [Lab6RenderTool]


class Lab6RenderTool(object):
    def __init__(self):
        """Define the tool (tool name is the name of the class)."""
        self.label = "Tool"
        self.description = ""
        self.canRunInBackground = False

    #Function to run the 3 parameters
    def getParameterInfo(self):
        """Define parameter definitions"""
        #Parameter 0 uses the saved .aprx to read from and DEFile gives the user a file browse button. Input allows the user to input.
        param0 = arcpy.Parameter(
            displayName="Working Project",
            name="workProject",
            datatype="DEFile",
            parameterType="Required",
            direction="Input"
        )

        #Parameter 1 gives the name of the layer to re-render (either for Structures or Trees). GPString is for a text box.
        param1 = arcpy.Parameter(
            displayName="Layer Name",
            name="layername",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )

        #Parameter 2 is for the full path of the new .aprx that the tool will save to. The file is saved as an ArcGIS Project which can then be opened and the
        #new re-rendered layer can be added to the current project. GPString again is for a text box.
        param2 = arcpy.Parameter(
            displayName="Output Project",
            name="OutputProj",
            datatype="GPString",
            parameterType="Required",
            direction="Input"
        )
        params = [param0, param1, param2] #Parameters 0, 1, and 2.
        return params #Returns the function.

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
        #progressor variables
        progressorTime = {
            'readTime': 2.5,
            'start': 0,
            'max':100,
            'step':25,
        }

        # Setup the progressor
        arcpy.SetProgressor("step", "Checking project and layer...", progressorTime['start'], 
        progressorTime['max'], progressorTime['step'])
        time.sleep(progressorTime['readTime'])
        # Add message to the results pane
        arcpy.AddMessage("Checking project and layer...")

        # Reference to our .aprx
        aprxFileAddress = parameters[0].valueAsText
        project = arcpy.mp.ArcGISProject(aprxFileAddress)
        layername = parameters[1].valueAsText
        outputFileAddr = parameters[2].valueAsText

        layers = project.listMaps('Map')[0].listLayers()
        for layer in layers:
            if layer.name != layername:
                continue
            if layer.isFeatureLayer:
                symbology = layer.symbology
                progressorStart(progressorTime)
                
                if hasattr(symbology, 'renderer'):
                    if layername == 'Trees':
                        # Update the copy's renderer to be 'GraduatedColorsRenderer'
                        symbology.updateRenderer('GraduatedColorsRenderer') #Graduated colors for re-render
                        # Tell arcpy which field we want to base our choropleth off of
                        symbology.renderer.classificationField = "Shape_Area" #Classify the values into different groups
                        progressIncrement(progressorTime)
                        # Set how many classes we'll have
                        symbology.renderer.breakCount = 5
                        # Set the color ramp
                        symbology.renderer.colorRamp = project.listColorRamps('Oranges (5 Classes)')[0] #5 classes for the orange color ramp symbology
                        # Set the layer's actual symbology equal to the copy's
                        layer.symbology = symbology # Very important step
                        progressorEnd(progressorTime)
                        
                    elif layername == 'Structures':
                        # Update the copy's renderer to be "UniqueValueRenderer"
                        symbology.updateRenderer('UniqueValueRenderer') #One color for each unique value
                        progressIncrement(progressorTime)
                        # Tells arcpy that we want to use "Type" as our unique value
                        symbology.renderer.fields = ["Type"]
                        # Set the layer's actual symbology equal to the copy's
                        layer.symbology = symbology # Very important step
                        progressorEnd(progressorTime)
                        
                    else:
                        print("We can't work with this layer")
            
        #There is where a new ArcGIS (.aprx) file is created with the new re-rendered layer. It can be opened and the layer can be dragged and dropped into the original project.
        project.saveACopy(outputFileAddr)
        return
