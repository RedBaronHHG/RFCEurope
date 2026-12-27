from CvPythonExtensions import *
import re
from Core import civilizations, get_data_from_upside_down_map, cities
from CityMapData import CITIES_MAP
from Events import handler

gc = CyGlobalContext()

# HHG (user 2026-12-23): the city name maps write special characters as XML entities ("L&#252;beck"); given to setName
# unchanged, the game stored the entity text literally - shown as "Luebeck" with a real umlaut, but the stored name was
# "L&#252;beck", so name lookups failed (F1: no selection and no build panel for such cities). Names are converted to
# real characters before setName; existing cities are converted at game start and on load.
_ENTITY = re.compile(r"&#(x?)([0-9a-fA-F]+);")


def decode_entities(sName):
    def _char(m):
        if m.group(1):
            return unichr(int(m.group(2), 16))
        return unichr(int(m.group(2)))
    return _ENTITY.sub(_char, unicode(sName))


def convert_stored_names():
    """Cities of any owner whose stored name still holds entity text get the converted name."""
    for iPlayer in range(gc.getMAX_PLAYERS()):
        pPlayer = gc.getPlayer(iPlayer)
        if not pPlayer.isAlive():
            continue
        (city, it) = pPlayer.firstCity(False)
        while city:
            sName = city.getName()
            if u"&#" in sName:
                city.setName(decode_entities(sName), False)
            (city, it) = pPlayer.nextCity(it, False)


@handler("OnLoad")
def on_load():
    convert_stored_names()  # HHG: saves made before the conversion


@handler("cityBuilt")
def on_city_built(city):
    assign_name(city)


@handler("cityAcquired")
def on_city_acquired(iOwner, iNewOwner, city):
    rename_cities(city, iNewOwner)


@handler("GameStart")
def on_game_start():
    # the WB file cannot handle special chars and long names properly
    # some of the cities intentionally have different names though (compared to the CNM), for example some Kievan cities
    for city in cities.majors().entities():
        rename_cities(city, city.getOwner())
    convert_stored_names()  # HHG: names from the scenario file (independent and barbarian cities)


def assign_name(city):
    """Names a city depending on its plot"""
    iOwner = city.getOwner()
    if iOwner < civilizations().majors().len():
        cityName = get_data_from_upside_down_map(CITIES_MAP, iOwner, city)
        if cityName != "-1":
            city.setName(decode_entities(cityName), False)  # HHG: was unicode(cityName) - the entity text stayed


def rename_cities(city, iNewOwner):
    """Renames a city depending on its owner"""
    if iNewOwner < civilizations().majors().len():
        cityName = get_data_from_upside_down_map(CITIES_MAP, iNewOwner, city)
        if cityName != "-1":
            city.setName(decode_entities(cityName), False)  # HHG: was unicode(cityName)


def lookup_name(city, iPlayer):
    """Looks up a city name in another player's map"""
    if iPlayer < civilizations().majors().len():
        cityName = get_data_from_upside_down_map(CITIES_MAP, iPlayer, city)
        if cityName == "-1":
            return "Unknown"
        else:
            return decode_entities(cityName)  # HHG: real characters (was the entity text)
