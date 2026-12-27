import Barbs
from Core import civilizations, location, player, plot
from CvPythonExtensions import CyGlobalContext  # HHG: 1.7.0-1 papal culture at game start
from CoreTypes import Building, Civ, Colony, Improvement  # HHG: + Civ, Colony
from Events import handler
from RFCUtils import getUniqueBuilding, spreadMajorCulture

iImpBeforeCity = 0


@handler("cityBuilt")
def spread_culture(city):
    iOwner = city.getOwner()
    if iOwner < civilizations().majors().len():
        spreadMajorCulture(iOwner, city.getX(), city.getY())


@handler("cityBuilt")
def remove_minor_cultures(city):
    # Rhye - delete culture of barbs and minor civs to prevent weird unhappiness
    for civ in civilizations().minors().ids():
        plot(city).setCulture(civ, 0, True)


@handler("improvementDestroyed")
def onImprovementDestroyed(iImprovement, iOwner, iX, iY):
    # Absinthe: Free walls if city is built on a fort
    # This is a hack for it, checking what was the improvement before the city was built
    # Saving the improvement type and coordinates here as a global variable, and accessing later in the onCityBuilt function
    global iImpBeforeCity
    iImpBeforeCity = 10000 * iImprovement + 100 * iX + 1 * iY


@handler("cityBuilt")
def free_building_when_city_built_over_improvement(city):
    # Absinthe: Free buildings if city is built on a tile improvement
    # The problem is that the improvement is auto-destroyed before the city is founded, and totally separately from this function,
    # thus a workaround is needed
    # Solution: getting the coordinates of the last destroyed improvement from a different file in a global variable
    # If the last destroyed improvement in the game is a fort, and it was in the same place as the city, then it's good enough for me
    # (only problem might be if currently there is no improvement on the city-founding tile, but the last destroyed improvement in the game
    # was a fort on the exact same plot some turns ago - but IMO that's not much of a stress of reality, there was a fort there after all)
    # Note that CvEventManager.iImpBeforeCity needs to have some initial value if a city is founded before the first destroyed improvement
    # adding an improvement in the scenario map to one of the preplaced Byzantine cities won't work perfectly:
    # while the improvement will be autorazed on the beginning of the 1st players turn when starting in 500AD, does nothing if you load a saved game

    iOwner = city.getOwner()
    tCity = (city.getX(), city.getY())
    iImpBeforeCityType = (iImpBeforeCity / 10000) % 100
    iImpBeforeCityX = (iImpBeforeCity / 100) % 100
    iImpBeforeCityY = iImpBeforeCity % 100
    # Absinthe: free walls if built on fort
    if iImpBeforeCityType == Improvement.FORT and (iImpBeforeCityX, iImpBeforeCityY) == tCity:
        city.setHasRealBuilding(getUniqueBuilding(iOwner, Building.WALLS), True)
    # Absinthe: free granary if built on hamlet
    if iImpBeforeCityType == Improvement.HAMLET and (iImpBeforeCityX, iImpBeforeCityY) == tCity:
        city.setHasRealBuilding(getUniqueBuilding(iOwner, Building.GRANARY), True)
    # Absinthe: free granary and +1 population if built on village or town
    if iImpBeforeCityType in [Improvement.TOWN, Improvement.VILLAGE]:
        if (iImpBeforeCityX, iImpBeforeCityY) == tCity:
            city.changePopulation(1)
            city.setHasRealBuilding(getUniqueBuilding(iOwner, Building.GRANARY), True)


@handler("cityBuilt")
def free_food_on_city_built(city):
    # Absinthe: Some initial food for all cities on foundation
    # So Leon and Roskilde for example don't lose a population in the first couple turns
    # Nor the indy cities on spawn (they start with zero-sized culture, so they shrink without some food reserves)
    # Currently 1/5 of the treshold of the next population growth
    city.setFood(city.growthThreshold() / 5)


@handler("unitPillage")
def spawn_barbs_when_pillage_cottage(pUnit, iImprovement, iRoute, iOwner):
    if plot(pUnit).countTotalCulture() == 0:
        if Improvement.COTTAGE <= iImprovement <= Improvement.TOWN:
            x, y = location(pUnit)
            Barbs.onImprovementDestroyed(x, y)


@handler("unitPillage")
def reduce_stability_with_pillage(pUnit, iImprovement, iRoute, iOwner):
    # TODO only when same religion?
    # TODO make announce?
    owner = pUnit.getOwner()
    if owner > -1 and owner < civilizations().majors().len():
        pPlayer = player(owner)
        pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() - 2)

# HHG - start: 1.7.0-1 papal culture at game start
gc = CyGlobalContext()


@handler("GameStart")
def restrict_papal_culture_on_start():
    # Loading the scenario spreads Rome's culture (2000 = Refined, radius 4) before the DLL's papal rule takes effect
    # (CvPlot::setCulture "3MiroPAPAL": the Pope's culture only within 2 tiles of his capital in each direction and at
    # most 3 tiles in sum; outside it is set to 0, but only at the next culture change of the tile). The turn-1 founding
    # of the Naples group (Barbs, 504) therefore refused Neapolis (59,24) as papal land, so 40% of the 500AD games had no
    # city in Apulia. Apply the same rule here, before any scripted founding.
    pCapital = gc.getPlayer(Civ.POPE).getCapitalCity()
    if pCapital.isNone():
        return
    iCapX = pCapital.getX()
    iCapY = pCapital.getY()
    for iDX in range(-6, 7):
        for iDY in range(-6, 7):
            if abs(iDX) <= 2 and abs(iDY) <= 2 and abs(iDX) + abs(iDY) <= 3:
                continue
            pPlot = gc.getMap().plot(iCapX + iDX, iCapY + iDY)
            if pPlot.isNone():
                continue
            if pPlot.getCulture(Civ.POPE) > 0:
                pPlot.setCulture(Civ.POPE, 0, True)


# HHG - end


# HHG - start: colony count for the colony upkeep (CvPlayer.cpp, "add colony upkeep" in the gold costs); the DLL
# raised it for every project (also the Encyclopedie and the East/West India Companies), now it is the number of colony
# projects of the player's team (the Colony list, Vinland included); set when a project is built and on load/start
def updateColonyCount(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    pTeam = gc.getTeam(pPlayer.getTeam())
    iCount = 0
    for iColony in Colony:
        iCount += pTeam.getProjectCount(iColony)
    pPlayer.setNumColonies(iCount)


@handler("projectBuilt")
def update_colony_count(city, project):
    if city.getOwner() < civilizations().majors().len():
        updateColonyCount(city.getOwner())


@handler("OnLoad")
def update_colony_counts_on_load():
    for iPlayer in civilizations().majors().ids():
        if gc.getPlayer(iPlayer).isAlive():
            updateColonyCount(iPlayer)


# HHG - end
