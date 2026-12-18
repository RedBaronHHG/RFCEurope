# HHG: "province type" renamed to "province level" (2026-12-10, names only: ProvinceLevel, get/setProvinceLevel, ...)
from CvPythonExtensions import CyGlobalContext
from Consts import WORLD_HEIGHT, WORLD_WIDTH
from Core import civilizations, debug
from CoreTypes import Civ, PlagueType, Religion, Technology

gc = CyGlobalContext()


def init():
    init_player_variables()
    init_provinces()
    debug("game", "Init.init()")


def init_player_variables():
    gc.setSizeNPlayers(
        WORLD_WIDTH,
        WORLD_HEIGHT,
        civilizations().majors().len(),
        civilizations().drop(Civ.BARBARIAN).len(),
        len(Technology),
        PlagueType.BUILDING_PLAGUE,
        len(Religion),
    )


def init_provinces():
    # HHG: the DLL reads the province map from Maps/CIV4MapInfos.xml (was handed over plot by plot from
    # ProvinceMapData.py); this call rebuilds it after a Python reload (at launch it runs before the XML load)
    gc.createProvinceCrossreferenceList()


# HHG: province level count and culture factors come from Provinces/CIV4ProvinceLevelInfos.xml (2026-12-14)
