# HHG: "province type" renamed to "province level" (2026-12-10, names only: ProvinceLevel, get/setProvinceLevel, ...)
from CvPythonExtensions import CyGlobalContext
from Core import get_scenario, civilization, civilizations, player, plot, year, cities, turn
from RFCUtils import refreshStabilityOverlay
from CoreTypes import Civ, Province, Event, Scenario, ProvinceLevel
from Events import handler

gc = CyGlobalContext()


@handler("GameStart")
def setup():
    # HHG: the start levels come from the civ entries (CIV4CivilizationInfos.xml <ProvinceLevels>), set by the DLL when
    # the players are created; a 1200 AD start replays the province changes of the births and dates before its start
    # turn, in time order (the dates were left out before, e.g. Norway/Denmark kept southern Italy as contested)
    if get_scenario() == Scenario.i1200AD:
        lChanges = []
        for civ in civilizations().majors():  # HHG: was main() - skipped Cordoba/Burgundy (not playable in 1200 AD)
            if year(civ.date.birth) < year(1200):
                lChanges.append((year(civ.date.birth), 0, civ.id, None))
            events = civ.event.provinces.get(Event.ON_DATETURN)
            if events is not None:
                for dateturn, provinces in events.items():
                    if year(dateturn) < turn():
                        lChanges.append((year(dateturn), 1, civ.id, provinces))
        lChanges.sort()
        for iTurn, iKind, iCiv, provinces in lChanges:
            if iKind == 0:
                onSpawn(iCiv)
            else:
                for province, province_level in provinces:
                    player(iCiv).setProvinceLevel(province, province_level)


def getStartProvinceLevel(iPlayer, iProvince):
    # HHG: the start level of a province for the player's civ (CIV4CivilizationInfos.xml <ProvinceLevels>)
    return gc.getCivilizationInfo(gc.getPlayer(iPlayer).getCivilizationType()).getProvinceLevel(iProvince)


def onSpawn(iPlayer):
    # when a new nations spawns, old nations in the region should lose some of their provinces
    events = civilization(iPlayer).event.provinces.get(Event.ON_SPAWN)
    if events is not None:
        for civ, province, province_level in events:
            player(civ).setProvinceLevel(province, province_level)

    refreshStabilityOverlay()


@handler("BeginGameTurn")
def checkTurn(iGameTurn):
    for civ in civilizations():
        events = civ.event.provinces.get(Event.ON_DATETURN)
        if events is not None:
            for dateturn, provinces in events.items():
                if iGameTurn == year(dateturn):
                    for province, province_level in provinces:
                        civ.player.setProvinceLevel(province, province_level)


def onCityBuilt(iPlayer, x, y):
    if not 0 <= iPlayer < Civ.POPE:  # HHG: was main() (playable civs: a respawned Burgundy/Cordoba in 1200 AD was left out)
        return
    civ = civilization(iPlayer)
    province = plot(x, y).getProvinceID()
    if civ.player.getProvinceLevel(province) == ProvinceLevel.POTENTIAL:
        civ.player.setProvinceLevel(province, ProvinceLevel.HISTORICAL)
        refreshStabilityOverlay()


@handler("cityAcquired")
def onCityAcquired(owner, iPlayer, city, bConquest, bTrade):
    if not 0 <= iPlayer < Civ.POPE:  # HHG: was main() (playable civs: a respawned Burgundy/Cordoba in 1200 AD was left out)
        return
    civ = civilization(iPlayer)
    province = city.getProvince()
    if civ.player.getProvinceLevel(province) == ProvinceLevel.POTENTIAL:
        civ.player.setProvinceLevel(province, ProvinceLevel.HISTORICAL)
        refreshStabilityOverlay()


def updatePotential(iPlayer):
    civ = civilization(iPlayer)
    for city in cities.owner(iPlayer).entities():
        province = city.getProvince()
        if civ.player.getProvinceLevel(province) == ProvinceLevel.POTENTIAL:
            civ.player.setProvinceLevel(province, ProvinceLevel.HISTORICAL)
    refreshStabilityOverlay()


def onRespawn(iPlayer):
    # Absinthe: reset the original potential provinces, but only if they wasn't changed to something entirely different later on
    civ = civilization(iPlayer)
    for province in Province:
        # HHG: was the start-HISTORICAL provinces (1.6.x refactor); r1282 reset the original potential ones
        if getStartProvinceLevel(iPlayer, province) != ProvinceLevel.POTENTIAL:
            continue
        if civ.player.getProvinceLevel(province) == ProvinceLevel.HISTORICAL:
            civ.player.setProvinceLevel(province, ProvinceLevel.POTENTIAL)

    # Absinthe: special respawn conditions
    events = civ.event.provinces.get(Event.ON_RESPAWN)
    if events is not None:
        for province, province_level in events:
            civ.player.setProvinceLevel(province, province_level)
