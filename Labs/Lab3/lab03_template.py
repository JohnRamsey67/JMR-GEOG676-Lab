
import os
import geopandas as gpd

BASE_DIR = r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab3"
DATA_DIR = r"C:\Users\John\JMR-GEOG676-Lab\Labs\Lab3\data.geojson"

class CensusTract:
    """Represents a census tract with its geoid, population, and geometry."""
    def __init__(self, geoid, population, geometry):
        self.geoid = geoid
        self.population = population
        self.geometry = geometry
    
    def calculate_population_density(self):
        """Calculates the population density of the census tract."""
        # calculate the population density based on geometry
        ### >>>>>>>>>>>> YOUR CODE HERE <<<<<<<<<<< ###
        area_square_meters = self.geometry.area

        if area_square_meters == 0:
            return None

        area_square_kilometers = area_square_meters / 1_000_000
        population_density = self.population / area_square_kilometers
        return population_density
        ### <<<<<<<<<<< END OF YOUR CODE <<<<<<<<<<< ###
if __name__ == "__main__":
    # read data
    file_path = DATA_DIR
    # load data into GeoDataFrame
    gdf = gpd.read_file(file_path)
    #CRS Meters
    gdf = gdf.to_crs(5070)  # Convert to meters
    # preview data
    print(gdf.head())
    print(gdf.columns)
    print(gdf.shape)
    print(gdf.dtypes)

    # calculate the Population Density based on geometry
    ### >>>>>>>>>>>> YOUR CODE HERE <<<<<<<<<<< ###
    # instantiate the CensusTract class
    census_tracts = []
    
    for _, row in gdf.iterrows():
        tract = CensusTract(
            geoid=row['GeoId'],
            population=row['Pop'],
            geometry=row['geometry']
        )
        census_tracts.append(tract)

    # calculate the population density for each census tract
    population_densities = []
    for tract in census_tracts:
        density = tract.calculate_population_density()
        population_densities.append(density)

    # create a new column for the population density and name it as 'Pop_Den_new'
    gdf['Pop_Den_new'] = population_densities

    ### <<<<<<<<<<< END OF YOUR CODE <<<<<<<<<<< ###

    # preview the data again
    print(gdf.head())
    