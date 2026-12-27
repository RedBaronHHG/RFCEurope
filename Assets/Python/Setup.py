from CvPythonExtensions import CyGlobalContext
from CoreTypes import Area, AreaType, Civ, Province, ProvinceLevel
from Events import handler
from Core import (
    civilizations,
    get_data_from_upside_down_map,
    location,
    debug,
    warn,
    plot as _plot,
    location as _location,
    plots,
)
from LocationsData import LAKE_LOCATIONS
from CityMapData import CITIES_MAP
from SettlerMapData import SETTLERS_MAP
from WarMapData import WARS_MAP
from StoredData import data

gc = CyGlobalContext()


@handler("GameStart")
def setup_gamestart():
    debug("game", "Setup: game start")
    setup()
    data.setup()


@handler("OnLoad")
def setup_on_load():
    debug("game", "Setup: game load")
    setup()
    gc.updateWithinSpawnDate()  # HHG: birth culture switch is not saved (DLL), recompute it after a load


def setup():
    init_player_maps()
    update_core()
    set_vizualization_areas()
    check_provinces()
    update_city_name()
    update_lake_id()
    debug("game", "Setup.setup()")


def init_player_maps():
    for civ in civilizations().majors():
        for plot in plots.all().entities():
            x, y = location(plot)
            gc.setSettlersMap(civ.id, y, x, SETTLERS_MAP[civ.key][y][x])
            gc.setWarsMap(civ.id, y, x, WARS_MAP[civ.key][y][x])


def check_provinces():
    # HHG: the DLL reads the provinces from Provinces/CIV4ProvinceInfos.xml; CoreTypes.Province must match it
    # (same names, same order); the per-plot province id comes from the DLL map (was update_province_id)
    if gc.getNumProvinceInfos() != len(Province):
        warn("provinces", "%d in CIV4ProvinceInfos.xml, %d in CoreTypes.Province", (gc.getNumProvinceInfos(), len(Province)))
    for province in Province:
        if gc.getInfoTypeForString("PROVINCE_" + province.name) != province.value:
            warn("provinces", "PROVINCE_%s is not entry %d of CIV4ProvinceInfos.xml", (province.name, province.value))
    # HHG: CoreTypes.ProvinceLevel must match Provinces/CIV4ProvinceLevelInfos.xml (same names, same order)
    if gc.getNumProvinceLevelInfos() != len(ProvinceLevel):
        warn("provinces", "%d levels in CIV4ProvinceLevelInfos.xml, %d in CoreTypes.ProvinceLevel", (gc.getNumProvinceLevelInfos(), len(ProvinceLevel)))
    for level in ProvinceLevel:
        if gc.getInfoTypeForString("PROVINCELEVEL_" + level.name) != level.value:
            warn("provinces", "PROVINCELEVEL_%s is not entry %d of CIV4ProvinceLevelInfos.xml", (level.name, level.value))


def update_city_name():
    for civ in civilizations().majors().filter(lambda c: c.id != Civ.POPE):  # HHG: was main() (playable civs only)
        for plot in plots.all().entities():
            value = get_data_from_upside_down_map(CITIES_MAP, civ.id, plot)
            _plot(plot).setCityNameMap(civ.id, value)


def update_lake_id():
    # HHG: one value per tile (was set once per lake, so every lake but the last of the table was overwritten with -1)
    for plot in plots.all().entities():
        value = -1
        for name, locations in LAKE_LOCATIONS.items():
            if _location(plot) in locations:
                value = name
                break
        plot.setLakeNameID(value)


def update_core():
    for civ in civilizations().majors():
        core_tile_min = civ.location.area[AreaType.CORE][Area.TILE_MIN]
        core_tile_max = civ.location.area[AreaType.CORE][Area.TILE_MAX]
        core_additional_tiles = civ.location.area[AreaType.CORE][Area.ADDITIONAL_TILES]
        normal_tile_min = civ.location.area[AreaType.NORMAL][Area.TILE_MIN]
        normal_tile_max = civ.location.area[AreaType.NORMAL][Area.TILE_MAX]
        normal_exception_tiles = civ.location.area[AreaType.NORMAL][Area.EXCEPTION_TILES]
        gc.setCoreNormal(
            civ.id,
            core_tile_min[0],
            core_tile_min[1],
            core_tile_max[0],
            core_tile_max[1],
            normal_tile_min[0],
            normal_tile_min[1],
            normal_tile_max[0],
            normal_tile_max[1],
            len(core_additional_tiles),
            len(normal_exception_tiles),
        )
        for tile in core_additional_tiles:
            gc.addCoreException(civ.id, *tile)
        for tile in normal_exception_tiles:
            gc.addNormalException(civ.id, *tile)


def set_vizualization_areas():
    # Absinthe: separate visualization function for spawn and respawn areas
    # set it to 1 in the GlobalDefines_Alt.xml if you want to enable it
    # hold down the shift key, and hover over the map
    # hold down the alt key, and hover over the map
    gc.setCoreToPlot(gc.getDefineINT("ENABLE_SPAWN_AREA_DISPLAY"))
    gc.setNormalToPlot(gc.getDefineINT("ENABLE_RESPAWN_AREA_DISPLAY"))
