# HHG: "province type" renamed to "province level" (2026-12-10, names only: ProvinceLevel, get/setProvinceLevel, ...)
# Rhye's and Fall of Civilization: Europe - Stability

from CvPythonExtensions import *
from Core import (
    every,
    get_scenario,
    civilization,
    civilizations,
    message,
    human,
    cities,
    text,
    turn,
    turns,
    year,
)
from Consts import MessageData
from CoreTypes import (
    Building,
    Civ,
    Civic,
    Project,
    Scenario,
    Religion,
    FaithPointBonusCategory,
    ProvinceLevel,
    SpecialParameter,
    UniquePower,
    StabilityCategory,
    Technology,
    Wonder,
)
from PyUtils import percentage_chance, rand
from RFCUtils import collapseImmune, getUniqueBuilding, killAndFragmentCiv
from Provinces import updatePotential
from Secession import revoltCity
from StoredData import data
from Events import handler

gc = CyGlobalContext()

# HHG 2026-12-14: tStabilityPenalty and the other values per province level moved to CIV4ProvinceLevelInfos.xml


def applyFoundingStability(iPlayer, iProv):
    # HHG 2026-12-14: permanent Expansion change for a city founded (or preplaced) in a province, value per
    # province level (CIV4ProvinceLevelInfos.xml iFoundingStability; core +1, contested -1, foreign -2)
    pPlayer = gc.getPlayer(iPlayer)
    iValue = gc.getProvinceLevelInfo(pPlayer.getProvinceLevel(iProv)).getFoundingStability()
    if iValue < 0 and gc.hasUP(iPlayer, UniquePower.STABILITY_BONUS_FOUNDING):
        return  # no instability with the Settler UP
    if iValue != 0:
        pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, iValue)


def changeLevelStability(pPlayer, iBase, iSwing):
    # HHG 2026-12-14: permanent Expansion change + short-term swing (city lost/conquered, values per province level)
    if iBase != 0:
        pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, iBase)
    if iSwing != 0:
        pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() + iSwing)


@handler("GameStart")
def setup():
    for iPlayer in civilizations().majors().ids():
        pPlayer = gc.getPlayer(iPlayer)
        for iCath in range(4):
            pPlayer.changeStabilityBase(iCath, -pPlayer.getStabilityBase(iCath))
            pPlayer.setStabilityVary(iCath, 0)
        pPlayer.setStabilitySwing(0)
    # Absinthe: bonus stability for the human player based on difficulty level
    iHandicap = gc.getGame().getHandicapType()
    if iHandicap == 0:
        gc.getPlayer(human()).changeStabilityBase(StabilityCategory.EXPANSION, 6)
    elif iHandicap == 1:
        gc.getPlayer(human()).changeStabilityBase(StabilityCategory.EXPANSION, 2)

    # Absinthe: Stability is accounted properly for stuff preplaced in the scenario file - from RFCE++
    for iPlayer in civilizations().majors().ids():
        pPlayer = gc.getPlayer(iPlayer)
        teamPlayer = gc.getTeam(pPlayer.getTeam())
        iCounter = 0
        for pCity in cities.owner(iPlayer).entities():
            iCounter += 1
            iOldStab = pPlayer.getStability()

            # Province stability
            applyFoundingStability(iPlayer, pCity.getProvinceID())  # HHG: shared with onCityBuilt

            # Building stability: only a chance for these, as all the permanent negative stability modifiers are missing up to the start
            if pCity.hasBuilding(
                getUniqueBuilding(iPlayer, Building.MANOR_HOUSE)
            ) and percentage_chance(70, strict=True):
                pPlayer.changeStabilityBase(StabilityCategory.ECONOMY, 1)
            if pCity.hasBuilding(
                getUniqueBuilding(iPlayer, Building.CASTLE)
            ) and percentage_chance(70, strict=True):
                pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, 1)
            if pCity.hasBuilding(
                getUniqueBuilding(iPlayer, Building.NIGHT_WATCH)
            ) and percentage_chance(70, strict=True):
                pPlayer.changeStabilityBase(StabilityCategory.CIVICS, 1)
            if pCity.hasBuilding(
                getUniqueBuilding(iPlayer, Building.COURTHOUSE)
            ) and percentage_chance(70, strict=True):
                pPlayer.changeStabilityBase(StabilityCategory.CITIES, 1)

        # Small boost for small civs
        if iCounter < 6:  # instead of the additional boost for the first few cities
            pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, (6 - iCounter) / 2 + 1)

        # Known techs which otherwise give instability should also give the penalty here
        for iTech in [
            Technology.FEUDALISM,
            Technology.GUILDS,
            Technology.GUNPOWDER,
            Technology.PROFESSIONAL_ARMY,
            Technology.NATIONALISM,
            Technology.CIVIL_SERVICE,
            Technology.ECONOMICS,
            Technology.MACHINERY,
            Technology.ARISTOCRACY,
        ]:
            if teamPlayer.isHasTech(iTech):
                gc.getPlayer(iPlayer).changeStabilityBase(StabilityCategory.ECONOMY, -1)

        # Absinthe: update all potential provinces at the start for all living players (needed for the scenario)
        if pPlayer.isAlive():
            updatePotential(iPlayer)

    # Absinthe: AI stability bonus - for civs that have a hard time at the beginning
    # 			for example France, Arabia, Bulgaria, Cordoba, Ottomans
    for iPlayer in civilizations().majors().filter(lambda c: c.id != Civ.POPE).ids():  # HHG: was main() (playable civs only)
        pPlayer = gc.getPlayer(iPlayer)
        if iPlayer != human():
            pPlayer.changeStabilityBase(
                StabilityCategory.EXPANSION, civilization(iPlayer).ai.stability_bonus
            )

    # Absinthe: update Byzantine stability on the start of the game
    if get_scenario() == Scenario.i500AD:
        # small stability boost for the human player for the first UHV
        if Civ.BYZANTIUM == human():
            pByzantium = gc.getPlayer(Civ.BYZANTIUM)
            pByzantium.changeStabilityBase(StabilityCategory.EXPANSION, 4)
        recalcEpansion(Civ.BYZANTIUM)


def recalcEpansion(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    pPlayer.setStabilityVary(StabilityCategory.EXPANSION, calcExpansion(iPlayer))


def calcExpansion(iPlayer, lDetails=None):
    # HHG 2026-12-14: calculation split from recalcEpansion (unchanged rules); lDetails collects the F2 hover lines
    # (label, value), which add up to the result
    pPlayer = gc.getPlayer(iPlayer)
    iExpStability = 0
    iCivic5 = pPlayer.getCivics(5)
    bIsUPLandStability = gc.hasUP(iPlayer, UniquePower.LESS_INSTABILITY_WITH_FOREIGN_LAND)
    iCivicBonus = 0
    iUPBonus = 0
    lLevelCities = [0] * gc.getNumProvinceLevelInfos()
    for pCity in cities.owner(iPlayer).entities():
        iProvType = pPlayer.getProvinceLevel(pCity.getProvince())
        CityName = pCity.getNameKey()
        assert 0 <= iProvType < gc.getNumProvinceLevelInfos(), (
            "Bad ProvinceLevel value for CityName (%s)" % CityName
        )

        iExpStability += gc.getProvinceLevelInfo(iProvType).getCityStability()  # HHG: was tStabilityPenalty
        lLevelCities[iProvType] += 1
        if iProvType <= ProvinceLevel.CONTESTED:
            if iCivic5 == Civic.IMPERIALISM:  # Imperialism
                iCivicBonus += 1
            if bIsUPLandStability:  # French UP
                iUPBonus += 1
    if lDetails is not None:
        for iLevel in range(len(lLevelCities) - 1, -1, -1):
            if lLevelCities[iLevel] > 0:
                lDetails.append((
                    text("TXT_KEY_STABILITY_HELP_LEVEL_CITIES", gc.getProvinceLevelInfo(iLevel).getDescription(), lLevelCities[iLevel]),
                    lLevelCities[iLevel] * gc.getProvinceLevelInfo(iLevel).getCityStability(),
                ))
        if iCivicBonus:
            lDetails.append((gc.getCivicInfo(Civic.IMPERIALISM).getDescription(), iCivicBonus))
        if iUPBonus:
            lDetails.append((text("TXT_KEY_STABILITY_HELP_UP"), iUPBonus))
    iExpStability += iCivicBonus  # Imperialism
    iExpStability += iUPBonus  # French UP
    if pPlayer.getCivics(5) != Civic.OCCUPATION:
        # HHG: each foreign/enemy city in your provinces, value per province level (iForeignCityStability:
        # core -3, historical -1), not with the Occupation civic
        for iLevel in range(gc.getNumProvinceLevelInfos() - 1, -1, -1):
            iValue = gc.getProvinceLevelInfo(iLevel).getForeignCityStability()
            if iValue != 0:
                iForeign = pPlayer.getForeignCitiesInMyProvinceLevel(iLevel)
                iExpStability += iValue * iForeign
                if lDetails is not None and iForeign > 0:
                    lDetails.append((
                        text("TXT_KEY_STABILITY_HELP_FOREIGN_CITIES", gc.getProvinceLevelInfo(iLevel).getDescription(), iForeign),
                        iValue * iForeign,
                    ))
    elif lDetails is not None:
        iForeign = 0
        for iLevel in range(gc.getNumProvinceLevelInfos()):
            if gc.getProvinceLevelInfo(iLevel).getForeignCityStability() != 0:
                iForeign += pPlayer.getForeignCitiesInMyProvinceLevel(iLevel)
        if iForeign > 0:
            lDetails.append((text("TXT_KEY_STABILITY_HELP_OCCUPATION", gc.getCivicInfo(Civic.OCCUPATION).getDescription()), 0))
    if pPlayer.getMaster() > -1:
        iExpStability += 8
        if lDetails is not None:
            lDetails.append((text("TXT_KEY_STABILITY_HELP_MASTER"), 8))
    if iCivic5 == Civic.VASSALAGE:
        iVassals = 3 * pPlayer.countVassals()
    else:
        iVassals = pPlayer.countVassals()
    iExpStability += iVassals
    if lDetails is not None and iVassals:
        lDetails.append((text("TXT_KEY_STABILITY_HELP_VASSALS", pPlayer.countVassals()), iVassals))
    iNumCities = pPlayer.getNumCities()
    if iPlayer in [Civ.OTTOMAN, Civ.MOSCOW]:  # five free cities for those two
        iNumCities = max(0, iNumCities - 5)
    iSize = iNumCities * iNumCities / 40
    iExpStability -= iSize
    if lDetails is not None and iSize:
        if iNumCities != pPlayer.getNumCities():
            lDetails.append((text("TXT_KEY_STABILITY_HELP_SIZE_FREE", pPlayer.getNumCities()), -iSize))
        else:
            lDetails.append((text("TXT_KEY_STABILITY_HELP_SIZE", pPlayer.getNumCities()), -iSize))
    return iExpStability



@handler("BeginGameTurn")
def checkTurn(iGameTurn):
    # Absinthe: logging AI stability levels
    if iGameTurn % 9 == 2:
        for iPlayer in civilizations().main().ids():
            pPlayer = gc.getPlayer(iPlayer)
            if pPlayer.getStability() != 0:
                print(
                    "AI stability check:",
                    pPlayer.getCivilizationDescription(0),
                    pPlayer.getStability(),
                )


@handler("BeginPlayerTurn")
def updateBaseStability(iGameTurn, iPlayer):
    # Base stability is temporary (i.e. turn-based) stability
    # 3Miro: this is called for every player
    if gc.getPlayer(iPlayer).isAlive() and iPlayer < civilizations().majors().len():
        if gc.getPlayer(iPlayer).getNumCities() > 0:
            pPlayer = gc.getPlayer(iPlayer)
            # Swing stability converges to zero very fast
            iStabilitySwing = pPlayer.getStabilitySwing()
            if iStabilitySwing < -3 or iStabilitySwing > 3:
                pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() / 2)
            elif iStabilitySwing < 0:
                pPlayer.setStabilitySwing(min(0, pPlayer.getStabilitySwing() + 2))
            elif iStabilitySwing > 0:
                pPlayer.setStabilitySwing(max(0, pPlayer.getStabilitySwing() - 2))

            # Absinthe: Anarchy swing stability gets halved every turn
            iStabSwingAnarchy = pPlayer.getStabSwingAnarchy()
            if iStabSwingAnarchy > 1:
                pPlayer.setStabSwingAnarchy(pPlayer.getStabSwingAnarchy() / 2)
            elif iStabSwingAnarchy == 1:
                pPlayer.setStabSwingAnarchy(0)

            # Absinthe: anarchy timer refreshes later in the turn, so it should be reduced by 1 if we want to have it on the correct turns (if nothing else then for the human player)
            # 			but this also means that all 1st turn instability has to be added directly on the revolution / converting - CvPlayer::revolution and CvPlayer::convert
            if pPlayer.getAnarchyTurns() - 1 > 0:
                recalcCivicCombos(iPlayer)
                recalcEpansion(iPlayer)
                iNumCities = pPlayer.getNumCities()

                if iPlayer != Civ.PRUSSIA:  # Absinthe: Prussian UP
                    if pPlayer.isHuman():
                        # Absinthe: anarchy base instability
                        pPlayer.changeStabilityBase(
                            StabilityCategory.CIVICS, min(0, max(-2, (-iNumCities + 4) / 7))
                        )  # 0 with 1-4 cities, -1 with 5-11 cities, -2 with at least 12 cities

                        # Absinthe: more constant swing instability during anarchy, instead of ever-increasing instability from it
                        iStabSwingAnarchy = pPlayer.getStabSwingAnarchy()
                        if (
                            iStabSwingAnarchy > 0
                        ):  # half of it is already included in the swing, we only add the other half
                            pPlayer.setStabSwingAnarchy(4)
                        else:  # safety net (should be positive, as we add it before the first check)
                            pPlayer.setStabSwingAnarchy(8)
                        pPlayer.setStabilitySwing(
                            pPlayer.getStabilitySwing() - pPlayer.getStabSwingAnarchy()
                        )

                    else:
                        # Absinthe: anarchy base instability
                        pPlayer.changeStabilityBase(
                            StabilityCategory.CIVICS, min(0, max(-1, (-iNumCities + 6) / 7))
                        )  # Absinthe: reduced for the AI: 0 with 1-6 cities, -1 with at least 7

                        # Absinthe: more constant swing instability during anarchy, instead of ever-increasing instability from it
                        iStabSwingAnarchy = pPlayer.getStabSwingAnarchy()
                        if (
                            iStabSwingAnarchy > 0
                        ):  # half of it is already included in the swing, we only add the other half
                            pPlayer.setStabSwingAnarchy(2)
                        else:  # safety net (should be positive, as we add it before the first check)
                            pPlayer.setStabSwingAnarchy(4)
                        pPlayer.setStabilitySwing(
                            pPlayer.getStabilitySwing() - pPlayer.getStabSwingAnarchy()
                        )

            if (
                pPlayer.getWarPeaceChange() == -1
            ):  # Whenever your nation switches from peace to the state of war (with a major nation)
                gc.getPlayer(iPlayer).changeStabilityBase(
                    StabilityCategory.CITIES, -1
                )  # 1 permanent stability loss, since your people won't appreciate leaving the state of peace
                pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() - 3)

            if (iGameTurn + iPlayer) % 3 == 0:  # Economy Check every 3 turns
                recalcEconomy(iPlayer)

            recalcCity(iPlayer)  # update city stability

            # Absinthe: Collapse dates for AI nations
            if (
                iGameTurn > year(civilization(iPlayer).date.collapse)
                and iPlayer != human()
                and pPlayer.isAlive()
            ):
                # Absinthe: -1 stability every 4 turns up to a total of -15 stability
                if every(4) and iGameTurn <= year(civilization(iPlayer).date.collapse) + turns(60):
                    pPlayer.changeStabilityBase(StabilityCategory.CITIES, -1)


def refreshBaseStability(iPlayer):  # Base stability is temporary (i.e. turn-based) stability
    # Absinthe: this is called upon entering the stability/finance screen (F2)

    pPlayer = gc.getPlayer(iPlayer)

    recalcCivicCombos(iPlayer)
    recalcEpansion(iPlayer)
    recalcEconomy(iPlayer)
    recalcCity(iPlayer)


def continentsNormalization(iGameTurn):  # Sedna17
    pass


@handler("cityBuilt")
def onCityBuilt(city):
    iPlayer = city.getOwner()
    if iPlayer < civilizations().majors().len():
        x, y = city.getX(), city.getY()
        iProv = gc.getMap().plot(x, y).getProvinceID()
        pPlayer = gc.getPlayer(iPlayer)
        applyFoundingStability(iPlayer, iProv)  # HHG: value per province level (iFoundingStability)
        if pPlayer.getNumCities() < 5:  # early boost to small civs
            pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, 1)
        recalcEpansion(iPlayer)
        recalcCivicCombos(iPlayer)


@handler("cityAcquired")
def onCityAcquired(iOwner, playerType, city, bConquest, bTrade):
    pOwner = gc.getPlayer(iOwner)
    pConq = gc.getPlayer(playerType)

    if city.hasBuilding(Wonder.ESCORIAL):
        pConq.setPicklefreeParameter(SpecialParameter.HAS_ESCORIAL, 1)
        pOwner.setPicklefreeParameter(SpecialParameter.HAS_ESCORIAL, 0)
    if city.hasBuilding(Wonder.STEPHANSDOM):
        pConq.setPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM, 1)
        pOwner.setPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM, 0)
    if city.hasBuilding(Wonder.SHRINE_OF_UPPSALA):
        pConq.setPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE, 1)
        pOwner.setPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE, 0)
    if city.hasBuilding(Wonder.KOUTOUBIA_MOSQUE):
        pConq.setPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE, 1)
        pOwner.setPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE, 0)
    if city.hasBuilding(Wonder.MAGNA_CARTA):
        pConq.setPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA, 1)
        pOwner.setPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA, 0)

    recalcCivicCombos(playerType)
    recalcCivicCombos(iOwner)
    iProv = city.getProvince()
    iProvOwnerType = pOwner.getProvinceLevel(iProv)
    iProvConqType = pConq.getProvinceLevel(iProv)

    if iOwner == Civ.SCOTLAND:  # Scotland UP part 2
        if iProvOwnerType >= ProvinceLevel.HISTORICAL:
            pOwner.changeStabilityBase(StabilityCategory.EXPANSION, -2)
            pOwner.setStabilitySwing(pOwner.getStabilitySwing() - 2)
        else:
            pOwner.setStabilitySwing(pOwner.getStabilitySwing() - 1)
    else:  # HHG: values per province level (iCityLostStability, iCityLostSwing)
        changeLevelStability(
            pOwner,
            gc.getProvinceLevelInfo(iProvOwnerType).getCityLostStability(),
            gc.getProvinceLevelInfo(iProvOwnerType).getCityLostSwing(),
        )

    # HHG: values per province level (iCityConqueredStability, iCityConqueredSwing)
    changeLevelStability(
        pConq,
        gc.getProvinceLevelInfo(iProvConqType).getCityConqueredStability(),
        gc.getProvinceLevelInfo(iProvConqType).getCityConqueredSwing(),
    )

    if pConq.getCivics(5) == Civic.OCCUPATION:
        pConq.changeStabilityBase(StabilityCategory.EXPANSION, 1)

    if (
        iOwner < civilizations().majors().len()
        and (city.getX(), city.getY()) == civilization(iOwner).location.capital
    ):
        if iOwner == Civ.SCOTLAND:  # Scotland UP part 2
            pOwner.changeStabilityBase(StabilityCategory.EXPANSION, -5)
            pOwner.setStabilitySwing(pOwner.getStabilitySwing() - 5)
        elif gc.hasUP(
            iOwner, UniquePower.NO_COLLAPSE_IN_CORE_AND_NORMAL_AREAS
        ):  # If Byzantium loses Constantinople, they should lose all non-core cities
            pOwner.changeStabilityBase(StabilityCategory.EXPANSION, -20)
            pOwner.setStabilitySwing(pOwner.getStabilitySwing() - 20)
        else:
            pOwner.changeStabilityBase(StabilityCategory.EXPANSION, -10)
            pOwner.setStabilitySwing(pOwner.getStabilitySwing() - 10)
    recalcEpansion(iOwner)
    recalcEpansion(playerType)


@handler("cityRazed")
def onCityRazed(city, iPlayer):
    iPreviousOwner = city.getOwner()
    if iPreviousOwner == iPlayer and city.getPreviousOwner() != -1:
        iPreviousOwner = city.getPreviousOwner()

    pPlayer = gc.getPlayer(iPlayer)
    pPreviousOwner = gc.getPlayer(iPreviousOwner)
    # HHG: the wonder is destroyed with the city: neither the razer (who got the effect with the conquest) nor the previous
    # owner keeps it (was set to 1 for the razer)
    if city.hasBuilding(Wonder.ESCORIAL):
        pPlayer.setPicklefreeParameter(SpecialParameter.HAS_ESCORIAL, 0)
        pPreviousOwner.setPicklefreeParameter(SpecialParameter.HAS_ESCORIAL, 0)
    if city.hasBuilding(Wonder.STEPHANSDOM):
        pPlayer.setPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM, 0)
        pPreviousOwner.setPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM, 0)
    if city.hasBuilding(Wonder.SHRINE_OF_UPPSALA):
        pPlayer.setPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE, 0)
        pPreviousOwner.setPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE, 0)
    if city.hasBuilding(Wonder.KOUTOUBIA_MOSQUE):
        pPlayer.setPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE, 0)
        pPreviousOwner.setPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE, 0)
    if city.hasBuilding(Wonder.MAGNA_CARTA):
        pPlayer.setPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA, 0)
        pPreviousOwner.setPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA, 0)
    recalcCivicCombos(iPlayer)
    recalcCivicCombos(iPreviousOwner)

    # Absinthe: city razing penalty - permanent, based on city population
    # note that the city is already reduced by 1 on city conquest, so city.getPopulation() is one less than the original size
    # so currently: 0 with 1-2 population, -1 with 3-5 population, -2 with 6-9 population, -3 with 10+ population
    iRazeStab = 0
    if city.getPopulation() >= 9:
        iRazeStab = 3
    elif city.getPopulation() >= 5:
        iRazeStab = 2
    elif city.getPopulation() >= 2:
        iRazeStab = 1
    # Absinthe: Norwegian UP - one less stability penalty
    if iPlayer == Civ.NORWAY:
        iRazeStab -= 1
    if iRazeStab > 0:
        pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, -iRazeStab)
    # temporary, 3 for everyone but Norway
    if iPlayer != Civ.NORWAY:
        pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() - 3)
    recalcEpansion(iPlayer)


@handler("techAcquired")
def onTechAcquired(iTech, iTeam, iPlayer):
    if (
        gc.getPlayer(iPlayer).isAlive()
        and turn() > year(civilization(iPlayer).date.birth)
        and iPlayer < civilizations().majors().len()
    ):
        if iTech in [
            Technology.FEUDALISM,
            Technology.GUILDS,
            Technology.GUNPOWDER,
            Technology.PROFESSIONAL_ARMY,
            Technology.NATIONALISM,
            Technology.CIVIL_SERVICE,
            Technology.ECONOMICS,
            Technology.MACHINERY,
            Technology.ARISTOCRACY,
        ]:
            gc.getPlayer(iPlayer).changeStabilityBase(StabilityCategory.ECONOMY, -1)


@handler("buildingBuilt")
def onBuildingBuilt(city, building_type):
    iPlayer = city.getOwner()
    if iPlayer < civilizations().majors().len():
        pPlayer = gc.getPlayer(iPlayer)
        if building_type == getUniqueBuilding(iPlayer, Building.MANOR_HOUSE):
            pPlayer.changeStabilityBase(StabilityCategory.ECONOMY, 1)
            recalcEconomy(iPlayer)
        elif building_type == getUniqueBuilding(iPlayer, Building.CASTLE):
            pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, 1)
            recalcEpansion(iPlayer)
        elif building_type == getUniqueBuilding(iPlayer, Building.NIGHT_WATCH):
            pPlayer.changeStabilityBase(StabilityCategory.CIVICS, 1)
            recalcCivicCombos(iPlayer)
        elif building_type == getUniqueBuilding(iPlayer, Building.COURTHOUSE):
            pPlayer.changeStabilityBase(StabilityCategory.CITIES, 1)
            recalcCity(iPlayer)
        elif building_type == Wonder.ESCORIAL:
            pPlayer.setPicklefreeParameter(SpecialParameter.HAS_ESCORIAL, 1)
        elif building_type == Wonder.STEPHANSDOM:
            pPlayer.setPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM, 1)
        elif building_type == Wonder.SHRINE_OF_UPPSALA:
            pPlayer.setPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE, 1)
        elif building_type == Wonder.KOUTOUBIA_MOSQUE:
            pPlayer.setPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE, 1)
        elif building_type == Wonder.MAGNA_CARTA:
            pPlayer.setPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA, 1)
        elif building_type == Building.PALACE:
            pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, -2)
            pPlayer.setStabilitySwing(pPlayer.getStabilitySwing() - 5)
            recalcEpansion(iPlayer)
        elif building_type == Building.RELIQUARY:
            pPlayer.changeStabilityBase(StabilityCategory.EXPANSION, 1)
            recalcEpansion(iPlayer)


@handler("projectBuilt")
def onProjectBuilt(city, project):
    if city.getOwner() < civilizations().majors().len():
        iPlayer = city.getOwner()
        pPlayer = gc.getPlayer(iPlayer)
        iCivic5 = pPlayer.getCivics(5)
        if project >= len(Project):
            pPlayer.changeStabilityBase(
                StabilityCategory.EXPANSION, -2
            )  # -2 stability for each colony
            if iCivic5 == Civic.COLONIALISM:
                pPlayer.changeStabilityBase(
                    StabilityCategory.EXPANSION, 1
                )  # one less stability penalty if civ is in Colonialism
        recalcEpansion(iPlayer)


# HHG: civic stability with the new civics: the DLL fires this after setting them (the anarchy instability runs before,
# with the old civics, and a revolution with 0 or 1 anarchy turn was not recalculated until another event)
@handler("playerChangeAllCivics")
def onPlayerChangeAllCivics(iPlayer):
    if iPlayer < civilizations().majors().len():
        recalcCivicCombos(iPlayer)


@handler("EndGameTurn")
def checkImplosion(iGameTurn):
    if iGameTurn > 14 and iGameTurn % 6 == 3:
        for iPlayer in civilizations().majors().filter(lambda c: c.id != Civ.POPE).ids():  # HHG: was main() (playable civs only)
            pPlayer = gc.getPlayer(iPlayer)
            # Absinthe: no city secession for 15 turns after spawn, for 10 turns after respawn
            if (
                pPlayer.isAlive()
                and iGameTurn >= year(civilization(iPlayer).date.birth) + turns(15)
                and iGameTurn >= data.players[iPlayer].last_respawn_turn + turns(10)
            ):
                iStability = pPlayer.getStability()
                # Absinthe: human player with very bad stability should have a much bigger chance for collapse
                if iStability < -14 and iPlayer == human():
                    if percentage_chance(-2 * iStability, strict=True):
                        # 30 chance with -15, 50% with -25, 70% with -35, 100% with -50 or less
                        if not collapseImmune(iPlayer):
                            collapseCivilWar(iPlayer, iStability)
                        else:  # HHG: immune to the collapse: a secession as on a failed roll (was nothing)
                            revoltCity(iPlayer, False)
                    else:  # when won't collapse, secession should always happen
                        revoltCity(iPlayer, False)
                # Absinthe: if stability is less than -3, there is a chance that the secession/revolt or collapse mechanics start
                # 			if more than 8 cities: high chance for secession mechanics, low chance for collapse
                # 			elif more than 4 cities: medium chance for collapse mechanics, medium chance for secession
                # 			otherwise big chance for collapse mechanics
                # 			the actual chance for both secession/revolt and total collapse is increasing with lower stability
                elif iStability < -3:
                    iRand1 = rand(10)
                    iRand2 = rand(10)
                    iRand3 = rand(10)
                    if pPlayer.getNumCities() > 8:
                        if iRand1 < 8:  # 80 chance for secession start
                            if iRand2 < (
                                -3 - iStability
                            ):  # 10% at -4, increasing by 10% with each point (100% with -13 or less)
                                revoltCity(iPlayer, False)
                        elif (
                            iRand3 < 1
                            and iGameTurn >= year(civilization(iPlayer).date.birth) + turns(20)
                            and not collapseImmune(iPlayer)
                        ):  # 10 chance for collapse start
                            if iRand2 < (
                                -1.5 - (iStability / 2)
                            ):  # 10% at -4, increasing by 10% with 2 points (100% with -22 or less)
                                collapseCivilWar(iPlayer, iStability)
                    elif pPlayer.getNumCities() > 4:
                        if iRand1 < 4:  # 40 chance for secession start
                            if iRand2 < (
                                -3 - iStability
                            ):  # 10% at -4, increasing by 10% with each point (100% with -13 or less)
                                revoltCity(iPlayer, False)
                        elif (
                            iRand3 < 4
                            and iGameTurn >= year(civilization(iPlayer).date.birth) + turns(20)
                            and not collapseImmune(iPlayer)
                        ):  # 40 chance for collapse start
                            if iRand2 < (
                                -1.5 - (iStability / 2)
                            ):  # 10% at -4, increasing by 10% with 2 points (100% with -22 or less)
                                collapseCivilWar(iPlayer, iStability)
                    elif (
                        iRand1 < 7
                        and iGameTurn >= year(civilization(iPlayer).date.birth) + turns(20)
                        and not collapseImmune(iPlayer)
                    ):  # 70 chance for collapse start
                        if iRand2 < (
                            -1.5 - (iStability / 2)
                        ):  # 10% at -4, increasing by 10% with 2 points (100% with -22 or less)
                            collapseCivilWar(iPlayer, iStability)


def collapseCivilWar(iPlayer, iStability):
    pPlayer = gc.getPlayer(iPlayer)
    iHuman = human()
    if iPlayer != iHuman:
        if gc.getPlayer(iHuman).canContact(iPlayer):
            message(
                iHuman,
                pPlayer.getCivilizationDescription(0)
                + " "
                + text("TXT_KEY_STABILITY_CIVILWAR_STABILITY"),
                color=MessageData.RED,
            )
        killAndFragmentCiv(iPlayer, False, False)
    elif pPlayer.getNumCities() > 1:
        message(
            iPlayer,
            text("TXT_KEY_STABILITY_CIVILWAR_STABILITY_HUMAN"),
            force=True,
            color=MessageData.RED,
        )
        killAndFragmentCiv(iPlayer, False, True)
        zeroStability(iPlayer)


def printStability(iGameTurn, iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    print(" Turn: ", iGameTurn)
    print(" ---------------- New Stability For " + pPlayer.getCivilizationShortDescription())
    print("                  Stability : ", pPlayer.getStability())
    print(
        "                  Cities    : ",
        pPlayer.getStabilityBase(StabilityCategory.CITIES)
        + pPlayer.getStabilityVary(StabilityCategory.CITIES),
    )
    print(
        "                  Civics    : ",
        pPlayer.getStabilityBase(StabilityCategory.CIVICS)
        + pPlayer.getStabilityVary(StabilityCategory.CIVICS),
    )
    print(
        "                  Economy   : ",
        pPlayer.getStabilityBase(StabilityCategory.ECONOMY)
        + pPlayer.getStabilityVary(StabilityCategory.ECONOMY),
    )
    print(
        "                  Expansion : ",
        pPlayer.getStabilityBase(StabilityCategory.EXPANSION)
        + pPlayer.getStabilityVary(StabilityCategory.EXPANSION),
    )


def zeroStability(iPlayer):  # Called by Stability.CheckImplosion
    pPlayer = gc.getPlayer(iPlayer)
    pPlayer.changeStabilityBase(
        StabilityCategory.CITIES,
        -pPlayer.getStabilityBase(StabilityCategory.CITIES),
    )
    pPlayer.changeStabilityBase(
        StabilityCategory.CIVICS,
        -pPlayer.getStabilityBase(StabilityCategory.CIVICS),
    )
    pPlayer.changeStabilityBase(
        StabilityCategory.ECONOMY,
        -pPlayer.getStabilityBase(StabilityCategory.ECONOMY),
    )
    pPlayer.changeStabilityBase(
        StabilityCategory.EXPANSION,
        -pPlayer.getStabilityBase(StabilityCategory.EXPANSION),
    )
    pPlayer.setStabilityVary(StabilityCategory.CITIES, 0)
    pPlayer.setStabilityVary(StabilityCategory.CIVICS, 0)
    pPlayer.setStabilityVary(StabilityCategory.ECONOMY, 0)
    pPlayer.setStabilityVary(StabilityCategory.EXPANSION, 0)
    pPlayer.setStabilitySwing(0)


def recalcCity(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    pPlayer.setStabilityVary(StabilityCategory.CITIES, calcCity(iPlayer))


def calcCity(iPlayer, lDetails=None):
    # HHG 2026-12-14: calculation split from recalcCity (unchanged rules); lDetails collects the F2 hover lines
    # (label, value), which add up to the result
    pPlayer = gc.getPlayer(iPlayer)
    iCivic4 = pPlayer.getCivics(4)
    iCivic5 = pPlayer.getCivics(5)
    iTotalHappy = pPlayer.calculateTotalCityHappiness() - pPlayer.calculateTotalCityUnhappiness()
    iCityStability = 0
    if pPlayer.getNumCities() == 0:
        iHappyStability = 0
    else:
        iHappyStability = (
            iTotalHappy / pPlayer.getNumCities()
        )  # +k stability for an average city happiness of at least k
    iAverageHappy = iHappyStability
    iAngryCities = 0
    iUnhealthyCities = 0
    iHurryCities = 0
    iNoGarrisonCities = 0
    iCivHealthStability = 0
    iHealthStability = 0
    iHurryStability = 0
    iMilitaryStability = 0
    iWarWStability = 0
    iReligionStability = 0
    iCivicReligionInstability = 0
    iCultureStability = 0
    for pCity in cities.owner(iPlayer).entities():
        # Absinthe: if your civ is healthy, bonus stability
        # 			if one of your is cities is unhealthy, -1 stability
        iCivHealthStability += pCity.goodHealth()
        iCivHealthStability -= pCity.badHealth(False)
        if pCity.goodHealth() - pCity.badHealth(False) < 0:
            iHealthStability -= 1
            iUnhealthyCities += 1
        if pCity.angryPopulation(0) > 0:
            iHappyStability -= 2
            iAngryCities += 1
        # Absinthe: This is the "We desire religious freedom!" unhappiness, from civics - currently from the Religious Law civic
        # 			also it is a negative counter with the current civic setup, so getReligionBadHappiness() == -1 with one non-state rel
        if pCity.getReligionBadHappiness() < 0:
            if not gc.hasUP(
                iPlayer, UniquePower.NO_INSTABILITY_WITH_FOREIGN_RELIGION
            ):  # Polish UP
                iCivicReligionInstability += 1
        if pCity.getHurryAngerModifier() > 0:
            iHurryStability -= 1
            iHurryCities += 1
        if pCity.getNoMilitaryPercentAnger() > 0:
            iMilitaryStability -= 1
            iNoGarrisonCities += 1
        # Absinthe: getWarWearinessPercentAnger is not a local variable for your cities, but a global one for your entire civ
        # 			it would results in 1 instability for each city if there is an ongoing war, thus I added some modifications below
        if pCity.getWarWearinessPercentAnger() > 10:
            iWarWStability -= 1
        bJewInstability = False
        if (
            iCivic4 != Civic.FREE_RELIGION
        ):  # Religious Tolerance negates stability penalties from non-state religions
            if not gc.hasUP(
                iPlayer, UniquePower.NO_INSTABILITY_WITH_FOREIGN_RELIGION
            ):  # Polish UP
                if pCity.getNumForeignReligions() > 0:
                    # only calculate if Judaism is not the State Religion
                    if pPlayer.getStateReligion() != Religion.JUDAISM:
                        bJewInstability = True
                    if iCivic4 == Civic.PAGANISM:  # Pagans are a bit more tolerant
                        iReligionStability -= 1
                    elif (
                        iPlayer == Civ.OTTOMAN
                    ):  # Janissary UP - not necessarily a historical aspect of it, but important for gameplay
                        # elif ( gc.hasUP( iPlayer, UniquePower.FREE_UNITS_WITH_FOREIGN_RELIGIONS )):
                        iReligionStability -= 1
                    else:
                        iReligionStability -= 2
                if (
                    pCity.getNumForeignReligions() > 1
                ):  # additional -1 stability for every further foreign religion
                    iReligionStability -= min(pCity.getNumForeignReligions() - 1, 3)
        # Absinthe: Jewish Quarter reduces religion instability if Judaism is present in the city
        if (
            bJewInstability
            and pCity.hasBuilding(Building.JEWISH_QUARTER)
            and pCity.isHasReligion(Religion.JUDAISM)
        ):  # only if there are some religious penalties present in the city
            iReligionStability += 1
        # Absinthe: -1 stability if own culture is less than 40% of total culture in a city, -2 stability if less than 20%
        iTotalCulture = pCity.countTotalCultureTimes100()
        if (
            (iTotalCulture > 0)
            and ((pCity.getCulture(iPlayer) * 10000) / iTotalCulture < 40)
            and not gc.hasUP(iPlayer, UniquePower.NO_UNHAPPINESS_WITH_FOREIGN_CULTURE)
        ):
            # Absinthe: 1 less instability with the Vassalage Civic, so only -1 with less than 20%, 0 otherwise
            if iCivic5 != Civic.SUBJUGATION:
                iCultureStability -= 1
            if (pCity.getCulture(iPlayer) * 10000) / iTotalCulture < 20:
                iCultureStability -= 1
    # Absinthe: if your civ is healthy, bonus stability
    iAverageHealth = 0
    if iCivHealthStability > 0:
        iCivHealthStability = (
            iCivHealthStability / pPlayer.getNumCities()
        )  # +k stability for an average city health of at least k
        iHealthStability += iCivHealthStability
        iAverageHealth = iCivHealthStability
    # Absinthe: reduced value for getReligionBadHappiness, shouldn't add -1 for each city if almost all of them has multiple religions
    # 			switching in and out of the civic won't result in that much fluctuation
    iCivicReligionInstability = min(pPlayer.getNumCities() / 2, iCivicReligionInstability)
    # Absinthe: persecution counter - cooldown is handled in Religions.checkTurn
    # 			1-3 means 1 instability, 4-6 means 2 instability, 7-9 means 3 instability, etc...
    iForeignReligions = iReligionStability
    iProsecutionCount = pPlayer.getProsecutionCount()
    if iProsecutionCount > 0:
        iReligionStability -= (iProsecutionCount + 2) / 3
    iPersecution = iReligionStability - iForeignReligions
    # Humans are far more competent then the AI, so the AI won't get all the penalties
    if pPlayer.isHuman():
        iCityStability += (
            iHappyStability
            + iHealthStability
            + iReligionStability
            - iCivicReligionInstability
            + iHurryStability
            + iCultureStability
            + iMilitaryStability
        )
        # HHG: was iWarWStability / 3 - 1 (also r1282): -1 at peace; Python 2 rounds -1/3 down to -1 already, so the
        # first war-weary city counts without the extra -1 (the AI formula has none)
        iWarWeariness = max(iWarWStability / 3, -10)
        iCityStability += iWarWeariness  # max 10 instability from war weariness
        iUncapped = iCityStability
        iCityStability = min(
            iCityStability, 8
        )  # max 8 extra stability from cities - don't want to add too many bonuses for runaway civs
    else:
        iWarWeariness = iWarWStability / 3
        iUncapped = (
            iHappyStability + iHealthStability + iReligionStability - iCivicReligionInstability
            + iHurryStability + iCultureStability + iMilitaryStability + iWarWeariness
        )
        iCityStability += max(iHappyStability, -5) + max(
            iHealthStability, -5
        )  # AI keeps very unhappy cities
        iCityStability += max(
            iReligionStability - iCivicReligionInstability + iHurryStability, -7
        ) + max(iCultureStability, -5)
        iCityStability += max(
            iMilitaryStability + iWarWStability / 3, -3
        )  # AI is also bad at handling war weariness
        iCityStability = min(max(iCityStability, -10), 8)
    if lDetails is not None:
        for sKey, iValue, iCount in (
            ("TXT_KEY_STABILITY_HELP_HAPPINESS", iAverageHappy, None),
            ("TXT_KEY_STABILITY_HELP_ANGRY", -2 * iAngryCities, iAngryCities),
            ("TXT_KEY_STABILITY_HELP_HEALTH", iAverageHealth, None),
            ("TXT_KEY_STABILITY_HELP_UNHEALTHY", -iUnhealthyCities, iUnhealthyCities),
            ("TXT_KEY_STABILITY_HELP_RELIGIONS", iForeignReligions, None),
            ("TXT_KEY_STABILITY_HELP_CIVIC_RELIGION", -iCivicReligionInstability, None),
            ("TXT_KEY_STABILITY_HELP_PERSECUTION", iPersecution, None),
            ("TXT_KEY_STABILITY_HELP_HURRY", iHurryStability, iHurryCities),
            ("TXT_KEY_STABILITY_HELP_GARRISON", iMilitaryStability, iNoGarrisonCities),
            ("TXT_KEY_STABILITY_HELP_WAR", iWarWeariness, None),
            ("TXT_KEY_STABILITY_HELP_CULTURE", iCultureStability, None),
            ("TXT_KEY_STABILITY_HELP_LIMIT", iCityStability - iUncapped, None),
        ):
            if iValue != 0:
                if iCount is None:
                    lDetails.append((text(sKey), iValue))
                else:
                    lDetails.append((text(sKey, iCount), iValue))
    iFaith = pPlayer.getFaithBenefit(FaithPointBonusCategory.BOOST_STABILITY)
    iCityStability += iFaith
    if lDetails is not None and iFaith:
        lDetails.append((text("TXT_KEY_STABILITY_HELP_FAITH"), iFaith))
    if pPlayer.getGoldenAgeTurns() > 0:
        iCityStability += 8
        if lDetails is not None:
            lDetails.append((text("TXT_KEY_STABILITY_HELP_GOLDEN_AGE"), 8))
    # Absinthe: Westminster Abbey faith-stability effect
    if pPlayer.countNumBuildings(Wonder.WESTMINSTER) > 0:
        # would be better, if the stability bonus was also only applied for Divine Monarchy?
        # if pPlayer.getCivics(0) == Civic.DIVINE_MONARCHY:
        iFaith = pPlayer.getFaith()
        iCityStability += iFaith / 20
        if lDetails is not None and iFaith / 20:
            lDetails.append((gc.getBuildingInfo(Wonder.WESTMINSTER).getDescription(), iFaith / 20))
    return iCityStability



def recalcCivicCombos(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    pPlayer.setStabilityVary(StabilityCategory.CIVICS, calcCivicCombos(iPlayer))


def calcCivicCombos(iPlayer, lDetails=None):
    # HHG 2026-12-14: calculation split from recalcCivicCombos (unchanged rules); lDetails collects the F2 hover lines
    # (label, value), which add up to the result
    # Note: this is more or less the only place where Civics are referenced, yet referring them by number makes this hard to read
    pPlayer = gc.getPlayer(iPlayer)
    iCivicGovernment = pPlayer.getCivics(0)
    iCivicLegal = pPlayer.getCivics(1)
    iCivicLabor = pPlayer.getCivics(2)
    iCivicEconomy = pPlayer.getCivics(3)
    iCivicReligion = pPlayer.getCivics(4)
    iCivicExpansion = pPlayer.getCivics(5)
    lCivics = [
        iCivicGovernment,
        iCivicLegal,
        iCivicLabor,
        iCivicEconomy,
        iCivicReligion,
        iCivicExpansion,
    ]
    lCombinations = [
        (iCivic1, iCivic2) for iCivic1 in lCivics for iCivic2 in lCivics if iCivic1 < iCivic2
    ]
    iCivicCombo = 0
    # Calculate the combinations
    for lCombination in lCombinations:
        iComboValue = getCivicCombinationStability(lCombination[0], lCombination[1])
        bMagnaCarta = False
        if (
            iComboValue < 0
            and pPlayer.getPicklefreeParameter(SpecialParameter.HAS_MAGNACARTA) == 1
        ):
            iComboValue = 0
            bMagnaCarta = True
        iCivicCombo += iComboValue
        if lDetails is not None and (iComboValue != 0 or bMagnaCarta):
            sLabel = text(
                "TXT_KEY_STABILITY_HELP_CIVIC_PAIR",
                gc.getCivicInfo(lCombination[0]).getDescription(),
                gc.getCivicInfo(lCombination[1]).getDescription(),
            )
            if bMagnaCarta:
                sLabel += u" (" + gc.getBuildingInfo(Wonder.MAGNA_CARTA).getDescription() + u")"
            lDetails.append((sLabel, iComboValue))
    lWonders = []
    if pPlayer.getPicklefreeParameter(SpecialParameter.HAS_STEPHANSDOM) == 1:
        if iCivicGovernment in [
            Civic.FEUDAL_MONARCHY,
            Civic.DIVINE_MONARCHY,
            Civic.LIMITE_DMONARCHY,
        ]:
            iCivicCombo += 2
            lWonders.append((Wonder.STEPHANSDOM, 2))
    if pPlayer.getPicklefreeParameter(SpecialParameter.HAS_UPPSALA_SHRINE) == 1:
        if iCivicReligion == Civic.PAGANISM:
            iCivicCombo += 3
            lWonders.append((Wonder.SHRINE_OF_UPPSALA, 3))
    if pPlayer.getPicklefreeParameter(SpecialParameter.HAS_KOUTOUBIA_MOSQUE) == 1:
        if iCivicLegal == Civic.RELIGIOUS_LAW:
            iCivicCombo += 4
            lWonders.append((Wonder.KOUTOUBIA_MOSQUE, 4))
    if lDetails is not None:
        for iWonder, iValue in lWonders:
            lDetails.append((gc.getBuildingInfo(iWonder).getDescription(), iValue))
    if iCivicLegal == Civic.BUREAUCRACY:  # Bureaucracy city cap
        if (
            iPlayer == Civ.NOVGOROD and pPlayer.getNumCities() > 6
        ):  # the penalties are halved for Novgorod
            iBureaucracyCap = (6 - pPlayer.getNumCities()) / 2
        else:
            iBureaucracyCap = 6 - pPlayer.getNumCities()
        if not pPlayer.isHuman():  # max -5 penalty for the AI
            iBureaucracyCap = max(-5, iBureaucracyCap)
        iCivicCombo += iBureaucracyCap
        if lDetails is not None and iBureaucracyCap:
            lDetails.append((
                text("TXT_KEY_STABILITY_HELP_CITY_LIMIT", gc.getCivicInfo(Civic.BUREAUCRACY).getDescription(), pPlayer.getNumCities()),
                iBureaucracyCap,
            ))
    if iCivicGovernment == Civic.MERCHANT_REPUBLIC:  # Merchant Republic city cap
        if (
            iPlayer == Civ.VENECIA and pPlayer.getNumCities() > 5
        ):  # the penalties are halved for Venice
            iMerchantRepublicCap = (5 - pPlayer.getNumCities()) / 2
        else:
            iMerchantRepublicCap = 5 - pPlayer.getNumCities()
        if not pPlayer.isHuman():  # max -5 penalty for the AI
            iMerchantRepublicCap = max(-5, iMerchantRepublicCap)
        iCivicCombo += iMerchantRepublicCap
        if lDetails is not None and iMerchantRepublicCap:
            lDetails.append((
                text("TXT_KEY_STABILITY_HELP_CITY_LIMIT", gc.getCivicInfo(Civic.MERCHANT_REPUBLIC).getDescription(), pPlayer.getNumCities()),
                iMerchantRepublicCap,
            ))
    return iCivicCombo



def getCivicCombinationStability(iCivic0, iCivic1):
    lCivics = set([iCivic0, iCivic1])

    if Civic.FEUDAL_MONARCHY in lCivics:
        if Civic.FEUDAL_LAW in lCivics:
            return 3

    if (
        Civic.DIVINE_MONARCHY in lCivics
    ):  # Divine Monarchy should have an appropriate religious civic
        if Civic.RELIGIOUS_LAW in lCivics:
            return 2
        if Civic.PAGANISM in lCivics:
            return -4
        if Civic.STATE_RELIGION in lCivics:
            return 2
        if Civic.THEOCRACY in lCivics:
            return 3
        if Civic.ORGANIZED_RELIGION in lCivics:
            return 4
        if Civic.FREE_RELIGION in lCivics:
            return -3

    if (
        Civic.LIMITE_DMONARCHY in lCivics
    ):  # Constitutional Monarchy and Republic both like enlightened civics
        if Civic.COMMON_LAW in lCivics:
            return 3
        if Civic.FREE_PEASANTRY in lCivics:
            return 2
        if Civic.FREE_LABOR in lCivics:
            return 2

    if (
        Civic.MERCHANT_REPUBLIC in lCivics
    ):  # Constitutional Monarchy and Republic both like enlightened civics
        if Civic.FEUDAL_LAW in lCivics:
            return -3
        if Civic.COMMON_LAW in lCivics:
            return 3
        if Civic.FREE_PEASANTRY in lCivics:
            return 2
        if Civic.FREE_LABOR in lCivics:
            return 2
        if Civic.TRADE_ECONOMY in lCivics:
            return 4
        if Civic.MERCANTILISM in lCivics:
            return -4
        if Civic.IMPERIALISM in lCivics:
            return -2

    if Civic.FEUDAL_LAW in lCivics:
        if Civic.SERFDOM in lCivics:
            return 3
        if Civic.FREE_PEASANTRY in lCivics:
            return -4
        if Civic.MANORIALISM in lCivics:
            return 2
        if Civic.VASSALAGE in lCivics:
            return 2

    if Civic.RELIGIOUS_LAW in lCivics:
        if Civic.PAGANISM in lCivics:
            return -5
        if Civic.THEOCRACY in lCivics:
            return 5
        if Civic.FREE_RELIGION in lCivics:
            return -3

    if Civic.COMMON_LAW in lCivics:
        if Civic.SERFDOM in lCivics:
            return -3
        if Civic.FREE_LABOR in lCivics:
            return 3
        if Civic.THEOCRACY in lCivics:
            return -4

    if Civic.SERFDOM in lCivics:
        if Civic.MANORIALISM in lCivics:
            return 2
        if Civic.TRADE_ECONOMY in lCivics:
            return -3

    if Civic.APPRENTICESHIP in lCivics:
        if Civic.GUILDS in lCivics:
            return 3

    return 0


def recalcEconomy(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    pPlayer.setStabilityVary(StabilityCategory.ECONOMY, calcEconomy(iPlayer))


def calcEconomy(iPlayer, lDetails=None):
    # HHG 2026-12-14: calculation split from recalcEconomy (unchanged rules); lDetails collects the F2 hover lines
    # (label, value), which add up to the result
    pPlayer = gc.getPlayer(iPlayer)
    iPopNum = pPlayer.getTotalPopulation()
    iImports = pPlayer.calculateTotalImports(YieldTypes.YIELD_COMMERCE)
    iExports = pPlayer.calculateTotalExports(YieldTypes.YIELD_COMMERCE)
    iFinances = pPlayer.getFinancialPower()
    iInflation = pPlayer.calculateInflatedCosts()
    iProduction = pPlayer.calculateTotalYield(YieldTypes.YIELD_PRODUCTION)
    iAgriculture = pPlayer.calculateTotalYield(YieldTypes.YIELD_FOOD)
    iLargeCities = 0
    for pCity in cities.owner(iPlayer).entities():
        iCityPop = pCity.getPopulation()
        if (
            iCityPop > 10
        ):  # large cities should have production bonus buildings, drop by 10 percent
            iProduction -= pCity.getYieldRate(YieldTypes.YIELD_PRODUCTION) / 10
            iLargeCities += 1
    iNumCities = pPlayer.getNumCities()
    if iNumCities > 0:
        iIndustrialStability = min(
            max(2 * (2 * iAgriculture + iProduction) / iPopNum - 14, -3), 3
        )  # this is 0 if the average yield per population is a little more than 2 food and 2 production (with bonuses)
        bEscorialIndustrial = False
        if (
            pPlayer.getPicklefreeParameter(SpecialParameter.HAS_ESCORIAL) == 1
        ):  # El Escorial no economic instability effect
            bEscorialIndustrial = iIndustrialStability < 0
            iIndustrialStability = max(iIndustrialStability, 0)
        iFinances = (
            iFinances * (100 - 20 * iLargeCities / iNumCities) / 100
        )  # between 80% and 100%, based on the number of large cities
        iFinancialStability = min(
            max((iFinances - iInflation + iImports + iExports) / iPopNum - 6, -4), 4
        )  # this is 0 if the average financial power per population is around 6
        bEscorialFinancial = False
        if (
            pPlayer.getPicklefreeParameter(SpecialParameter.HAS_ESCORIAL) == 1
        ):  # El Escorial no economic instability effect
            bEscorialFinancial = iFinancialStability < 0
            iFinancialStability = max(iFinancialStability, 0)
        if lDetails is not None:
            for sKey, iValue, bEscorial in (
                ("TXT_KEY_STABILITY_HELP_PRODUCTION", iIndustrialStability, bEscorialIndustrial),
                ("TXT_KEY_STABILITY_HELP_FINANCES", iFinancialStability, bEscorialFinancial),
            ):
                sLabel = text(sKey)
                if bEscorial:
                    sLabel += u" (" + gc.getBuildingInfo(Wonder.ESCORIAL).getDescription() + u")"
                lDetails.append((sLabel, iValue))
        return iFinancialStability + iIndustrialStability
    return 0


# HHG 2026-12-14 - start: F2 hover help (Finance advisor stability panels, WIDGET_GENERAL markers, BUG/WidgetUtil.py)
STABILITY_HELP_TITLE = 7810
STABILITY_HELP_CATEGORIES = {
    7811: StabilityCategory.CITIES,
    7812: StabilityCategory.CIVICS,
    7813: StabilityCategory.ECONOMY,
    7814: StabilityCategory.EXPANSION,
}
STABILITY_HELP_SWING = 7815
STABILITY_HELP_NAMES = {
    StabilityCategory.CITIES: "TXT_KEY_STABILITY_PARAMETER_CITIES",
    StabilityCategory.CIVICS: "TXT_KEY_STABILITY_PARAMETER_CIVICS",
    StabilityCategory.ECONOMY: "TXT_KEY_STABILITY_PARAMETER_ECONOMY",
    StabilityCategory.EXPANSION: "TXT_KEY_STABILITY_PARAMETER_EXPANSION",
}
STABILITY_HELP_CALCS = {
    StabilityCategory.CITIES: calcCity,
    StabilityCategory.CIVICS: calcCivicCombos,
    StabilityCategory.ECONOMY: calcEconomy,
    StabilityCategory.EXPANSION: calcExpansion,
}
# level thresholds as RFCUtils.stability: (text key, lowest value or None, highest value or None)
STABILITY_HELP_LEVELS = (
    ("TXT_KEY_STABILITY_VERYSOLID", 25, None),
    ("TXT_KEY_STABILITY_SOLID", 15, 24),
    ("TXT_KEY_STABILITY_STABLE", 5, 14),
    ("TXT_KEY_STABILITY_SHAKY", -5, 4),
    ("TXT_KEY_STABILITY_UNSTABLE", -15, -6),
    ("TXT_KEY_STABILITY_COLLAPSING", None, -16),
)


def formatStabilityValue(iValue):
    if iValue > 0:
        return text("TXT_KEY_STABILITY_HELP_POSITIVE", iValue)
    if iValue < 0:
        return text("TXT_KEY_STABILITY_HELP_NEGATIVE", iValue)
    return u"0"


def getStabilityHelpLine(sLabel, iValue):
    return text("[ICON_BULLET]") + sLabel + u": " + formatStabilityValue(iValue)


def getCategoryTotal(pPlayer, iCategory):
    return pPlayer.getStabilityBase(iCategory) + pPlayer.getStabilityVary(iCategory)


def getStabilityWidgetHelp(iData1, iPlayer):
    # hover text of the F2 stability title (7810), the four category panels (7811-7814) and the swing panel (7815)
    pPlayer = gc.getPlayer(iPlayer)
    lLines = []
    if iData1 == STABILITY_HELP_TITLE:
        iStability = pPlayer.getStability()
        for iCategory in (
            StabilityCategory.CITIES,
            StabilityCategory.CIVICS,
            StabilityCategory.ECONOMY,
            StabilityCategory.EXPANSION,
        ):
            lLines.append(getStabilityHelpLine(text(STABILITY_HELP_NAMES[iCategory]), getCategoryTotal(pPlayer, iCategory)))
        lLines.append(getStabilityHelpLine(text("TXT_KEY_STABILITY_PARAMETER_SWING"), pPlayer.getStabilitySwing()))
        lLines.append(u"")
        for sKey, iLow, iHigh in STABILITY_HELP_LEVELS:
            if iHigh is None:
                sLine = text("TXT_KEY_STABILITY_HELP_LEVEL_ABOVE", text(sKey), iLow)
            elif iLow is None:
                sLine = text("TXT_KEY_STABILITY_HELP_LEVEL_BELOW", text(sKey), iHigh + 1)
            else:
                sLine = text("TXT_KEY_STABILITY_HELP_LEVEL_RANGE", text(sKey), iLow, iHigh)
            if (iLow is None or iStability >= iLow) and (iHigh is None or iStability <= iHigh):
                sLine = text("TXT_KEY_STABILITY_HELP_CURRENT_LEVEL", sLine)
            lLines.append(sLine)
        lLines.append(u"")
        lLines.append(text("TXT_KEY_STABILITY_HELP_SECESSION"))
    elif iData1 == STABILITY_HELP_SWING:
        lLines.append(text("TXT_KEY_STABILITY_PARAMETER_SWING") + u": " + formatStabilityValue(pPlayer.getStabilitySwing()))
        lLines.append(text("TXT_KEY_STABILITY_HELP_SWING"))
    elif iData1 in STABILITY_HELP_CATEGORIES:
        iCategory = STABILITY_HELP_CATEGORIES[iData1]
        iBase = pPlayer.getStabilityBase(iCategory)
        iVary = pPlayer.getStabilityVary(iCategory)
        lLines.append(text("TXT_KEY_STABILITY_HELP_SPLIT", text(STABILITY_HELP_NAMES[iCategory]), iBase + iVary, iBase, iVary))
        lDetails = []
        STABILITY_HELP_CALCS[iCategory](iPlayer, lDetails)
        for sLabel, iValue in lDetails:
            lLines.append(getStabilityHelpLine(sLabel, iValue))
        lLines.append(getStabilityHelpLine(text("TXT_KEY_STABILITY_HELP_PERMANENT"), iBase))
    return u"\n".join(lLines)


# HHG - end
