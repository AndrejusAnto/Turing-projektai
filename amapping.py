from shapely.geometry import Polygon
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import geopandas as gpd
import seaborn as sns
import pandas as pd


def map_states(states_geo: pd.DataFrame)->None:
    """Funtion to map usa states geographical information"""
    vmin, vmax = states_geo["Count"].min(), states_geo["Count"].max()
    norm_colors = mcolors.Normalize(vmin=vmin, vmax=vmax)
    mapper = plt.cm.ScalarMappable(norm=norm_colors, cmap=plt.cm.Blues)
    
    states_geo["value_determined_color"] = states_geo["Count"].apply(
                lambda x: mcolors.to_hex(mapper.to_rgba(x))
    )
    vis_states = states_geo.to_crs("EPSG:2163")

    fig, ax = plt.subplots(1, figsize=(18, 14))
    ax.axis('off')
    ax.set_title('Number Of Respondents Across States', fontdict={'fontsize': '35', 'fontweight' : '1'})
    fig = ax.get_figure()
    cbax = fig.add_axes([0.89, 0.21, 0.03, 0.31])   
    cbax.set_title('Number Of Respondents\n', fontdict={'fontsize': '15', 'fontweight' : '0'})
    sm = plt.cm.ScalarMappable(cmap="Blues", norm=plt.Normalize(vmin=vmin, vmax=vmax))
    fig.colorbar(sm, cax=cbax)
    tick_font_size = 12
    cbax.tick_params(labelsize=tick_font_size)

    # Creating main map, but exluding Alaska and Hawwai. 
    # We will create seperate 'maps' for them with cliped western islands.
    # Note: we're going state by state here because of unusual coloring behavior when 
    # trying to plot the entire dataframe using the "value_determined_color" column
    for row in vis_states.itertuples():
        # exluding Alaska and Hawwai states
        if row.stusps not in ['AK']:
            vs = vis_states[vis_states.stusps==row.stusps]
            c = states_geo[states_geo.stusps==row.stusps].value_determined_color.values
            # saving centroid info of each state         
            x, y = vs.geometry.centroid.x, vs.geometry.centroid.y
            ax.annotate(text=vs.stusps.values[0], xy=(x, y), ha='center', fontsize=14)
            vs.plot(color=c, linewidth=0.8, ax=ax, edgecolor='0.8')

    # We have to 'cut' Alaska and Hawaii, so it would be possible to plot on figure next to main map.
    # Alaska 
    akax = fig.add_axes([0.1, 0.17, 0.2, 0.19])
    akax.axis('off')

    # creating polygon to 'cut' western islands of Alaska
    polygon = Polygon([(-170,50),(-170,72),(-140, 72),(-140,50)])

    # saving geo info of Alaska
    alaska_gdf = states_geo[states_geo.stusps=='AK']

    # finding centroid of state
    a_x, a_y = polygon.centroid.x+4, polygon.centroid.y+4

    akax.annotate(text=alaska_gdf.stusps.values[0], xy=(a_x, a_y), ha='center', fontsize=14)
    alaska_gdf.clip(polygon).plot(
        color=alaska_gdf["value_determined_color"], linewidth=0.8, ax=akax, edgecolor="0.8"
    )
