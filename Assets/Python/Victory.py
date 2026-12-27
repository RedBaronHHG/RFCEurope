from CvPythonExtensions import *
from Core import (
    civ_name,
    info,
    civilization,
    get_scenario,  # HHG
    companies,
    civilizations,
    message,
    human,
    player,
    plot,
    show,
    team,
    text,
    turn,
    turns,
    year,
    plots,
    cities,
    region,  # HHG: goal regions
)
from CoreTypes import (
    Building,
    Scenario,  # HHG
    City,
    Civ,
    Civic,
    Colony,
    Company,
    Project,
    ProvinceStatus,
    Specialist,
    StabilityCategory,
    Religion,
    Improvement,
    Technology,
    Bonus,
    Wonder,
    Province,
)
from LocationsData import CITIES, CIV_CAPITAL_LOCATIONS
from PyUtils import rand, shuffle  # HHG: + shuffle
from RFCUtils import calculateDistance, countAchievedGoals, getNumberCargoShips, getMostAdvancedCiv
import UniquePowers
from StoredData import data
# HHG: import random removed (all draws use the synced PyUtils helpers)
from Events import handler
from Consts import MessageData

gc = CyGlobalContext()


tByzantiumControl = region("REGION_RENOVATIO_IMPERII")  # HHG: Provinces/CIV4RegionInfos.xml
tByzantiumControlII = region("REGION_BYZANTINE_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tFrankControl = region("REGION_CAROLINGIAN_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
# HHG: UHV1 of a 1200AD start - the French provinces of England's UHV1 (The Hundred Years' War)
tFranceControl1200AD = region("REGION_ANGEVIN_FRANCE")  # HHG: Provinces/CIV4RegionInfos.xml
# HHG: UHV2 of a 1200AD start - hold the Balkan and Anatolian core, take back Anatolikon, Charsianon and Colonea
tByzantiumControlII1200AD = region("REGION_BYZANTINE_EMPIRE_1200AD")  # HHG: Provinces/CIV4RegionInfos.xml
# HHG: UHV1 of a 1200AD start - Lord of Thrace (Skafida 1304): Thrace (Hadrianopolis is Byzantine at the start)
tBulgariaControl1200AD = [Province.THRACE]
# HHG: UHV2 of a 1200AD start - The Tarnovo School: an Orthodox cathedral in Tarnovo (scenario city tile)
tTarnovo = (75, 29)
# HHG: UHV1 of a 1200AD start - The Return to Dalmatia (whole coast Venetian again by 1420; Zara is Hungarian at the start)
tVenetianControl1200AD = [Province.DALMATIA]
# HHG: UHV1 of a 1200AD start - The Treaty of Ribe (1460): Holstein (Lubeck, German at the start)
tDenmarkControl1200AD = [Province.HOLSTEIN]
# HHG: UHV1 of a 1200AD start - The Old Covenant: Iceland (Reykjavik is independent at the start)
tNorwayControl1200AD = [Province.ICELAND]
tArabiaControlI = region("REGION_ARAB_CONQUESTS")  # HHG: Provinces/CIV4RegionInfos.xml
tArabiaControlII = region("REGION_ARAB_LEVANT")  # HHG: Provinces/CIV4RegionInfos.xml
tBulgariaControl = region("REGION_FIRST_BULGARIAN_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tCordobaWonders = [  # HHG: in the order of the goal text (the two Patronage wonders side by side on the Victory screen)
    Wonder.ALHAMBRA,
    Wonder.GARDENS_AL_ANDALUS,
    Wonder.LA_MEZQUITA,
]
tCordobaIslamize = region("REGION_IBERIA")  # HHG: Provinces/CIV4RegionInfos.xml
tNorwayControl = region("REGION_VIKING_RAIDS")  # HHG: Provinces/CIV4RegionInfos.xml
tNorwayOutrank = [
    Civ.SWEDEN,
    Civ.DENMARK,
    Civ.SCOTLAND,
    Civ.ENGLAND,
    Civ.GERMANY,
    Civ.FRANCE,
]
tVenetianControl = region("REGION_ADRIATIC")  # HHG: Provinces/CIV4RegionInfos.xml
tVenetianControlII = region("REGION_STATO_DA_MAR")  # HHG: Provinces/CIV4RegionInfos.xml
# HHG: UHV2 of a 1200AD start (the 1204 goal lies 2 turns after the start): Crete and Morea by 1261
# (Constantinople dropped 2026-12-15: Walls + Castle + Theodosian Walls, not takeable in 21 turns)
tVenetianControlII1200AD = [Province.MOREA, Province.CRETE]
tBurgundyControl = region("REGION_BURGUNDIAN_STATE")  # HHG: Provinces/CIV4RegionInfos.xml
tBurgundyOutrank = [Civ.FRANCE, Civ.ENGLAND, Civ.GERMANY]
tGermanyControl = region("REGION_HOLY_ROMAN_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tGermanyControlII = region("REGION_PEACE_OF_WESTPHALIA")  # HHG: Provinces/CIV4RegionInfos.xml
tKievControl = region("REGION_KIEVAN_RUS")  # HHG: Provinces/CIV4RegionInfos.xml
tHungaryControl = region("REGION_CORVINUS")  # HHG: Provinces/CIV4RegionInfos.xml
tOutsideEurope = region("REGION_OUTSIDE_EUROPE")  # HHG: land not counted as Europe (LIT2)
tHungaryControlII = region("REGION_OTTOMAN_BALKANS")  # HHG: Provinces/CIV4RegionInfos.xml
tSpainConvert = region("REGION_IBERIA")  # HHG: Provinces/CIV4RegionInfos.xml
tPolishControl = region("REGION_JAGIELLONIAN")  # HHG: Provinces/CIV4RegionInfos.xml
tGenoaControl = region("REGION_GENOESE_COLONIES")  # HHG: Provinces/CIV4RegionInfos.xml
tEnglandControl = region("REGION_ANGEVIN_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tPortugalControlI = region("REGION_ATLANTIC_ISLANDS")  # HHG: Provinces/CIV4RegionInfos.xml
tPortugalControlII = region("REGION_PORTUGUESE_MOROCCO")  # HHG: Provinces/CIV4RegionInfos.xml
tAustriaControl = region("REGION_HABSBURG_LANDS")  # HHG: Provinces/CIV4RegionInfos.xml
tOttomanControlI = region("REGION_OTTOMAN_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tOttomanWonders = [
    Wonder.TOPKAPI_PALACE,
    Wonder.BLUE_MOSQUE,
    Wonder.SELIMIYE_MOSQUE,
    Wonder.TOMB_AL_WALID,
]
tOttomanControlII = region("REGION_VIENNA_KRAKOW")  # HHG: Provinces/CIV4RegionInfos.xml
tMoscowControl = region("REGION_ALL_RUSSIA")  # HHG: Provinces/CIV4RegionInfos.xml
tSwedenControl = region("REGION_FINLAND")  # HHG: Provinces/CIV4RegionInfos.xml
tNovgorodControl = region("REGION_LORD_NOVGOROD")  # HHG: Provinces/CIV4RegionInfos.xml
tMoroccoControl = region("REGION_ALMOHAD_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tAragonControlI = region("REGION_CROWN_OF_ARAGON")  # HHG: Provinces/CIV4RegionInfos.xml
tAragonControlII = region("REGION_ARAGONESE_MEDITERRANEAN")  # HHG: Provinces/CIV4RegionInfos.xml
tPrussiaControlI = region("REGION_TEUTONIC_ORDER")  # HHG: Provinces/CIV4RegionInfos.xml
tPrussiaDefeat = [
    Civ.AUSTRIA,
    Civ.MOSCOW,
    Civ.GERMANY,
    Civ.SWEDEN,
    Civ.FRANCE,
    Civ.CASTILE,
]
tScotlandControl = region("REGION_CELTIC_FRINGE")  # HHG: Provinces/CIV4RegionInfos.xml
tDenmarkControlI = region("REGION_NORTH_SEA_EMPIRE")  # HHG: Provinces/CIV4RegionInfos.xml
tDenmarkControlIII = region("REGION_KALMAR_UNION")  # HHG: Provinces/CIV4RegionInfos.xml

totalLand = gc.getMap().getLandPlots()


@handler("GameStart")
def setup():
    data.ignore_ai_uhv = gc.getDefineINT("NO_AI_UHV_CHECKS") == 1
    if data.ignore_ai_uhv:
        for iPlayer in civilizations().majors().ids():
            if human() != iPlayer:
                setAllUHVFailed(iPlayer)


def setAllUHVFailed(iCiv):
    pPlayer = gc.getPlayer(iCiv)
    for i in range(3):
        pPlayer.setUHV(i, 0)


@handler("cityBuilt")
def portugal_uhv_1(city):
    # Portugal UHV 1: Settle 3 cities on the Azores, Canaries and Madeira and 2 in Morocco, Tetouan and Oran
    iPlayer = city.getOwner()
    if iPlayer == Civ.PORTUGAL:
        if isPossibleUHV(iPlayer, 0, False):
            iProv = city.getProvince()
            if iProv in tPortugalControlI or iProv in tPortugalControlII:
                iCounter = player(Civ.PORTUGAL).getUHVCounter(0)
                iIslands = iCounter % 100
                iAfrica = iCounter / 100
                if iProv in tPortugalControlI:
                    iIslands += 1
                else:
                    iAfrica += 1
                if iIslands >= 3 and iAfrica >= 2:
                    wonUHV(Civ.PORTUGAL, 0)
                player(Civ.PORTUGAL).setUHVCounter(0, iAfrica * 100 + iIslands)


@handler("religionFounded")
def onReligionFounded(iReligion, iFounder):
    # Germany UHV 2: Start the Reformation (Found Protestantism)
    # HHG: + isPossibleUHV (an AI goal set to failed at the start was turned into a win with +3 stability)
    if iReligion == Religion.PROTESTANTISM and isPossibleUHV(Civ.GERMANY, 1, False):
        if iFounder == Civ.GERMANY:
            wonUHV(Civ.GERMANY, 1)
        else:
            lostUHV(Civ.GERMANY, 1)


@handler("cityAcquired")
def onCityAcquired(owner, iNewOwner, city, bConquest, bTrade):
    if not gc.getGame().isVictoryValid(7):  # Victory 7 == historical
        return

    iPlayer = owner
    iGameTurn = turn()

    # Bulgaria UHV 3: Do not lose a city to Barbarians, Mongols, Byzantines, or Ottomans before 1396
    if iPlayer == Civ.BULGARIA:
        if isPossibleUHV(iPlayer, 2, False):
            if iGameTurn <= year(1396):
                if iNewOwner in [Civ.BARBARIAN, Civ.BYZANTIUM, Civ.OTTOMAN]:
                    # conquered and flipped cities always count
                    # for traded cities, there should be a distinction between traded in peace (gift) and traded in ending a war (peace negotiations)
                    # instead of that, we check if the civ is at peace when the trade happens
                    # TODO#BUG# unfortunately the trade deal just ending a war is taken into account as a peace deal - maybe check if there was a war in this turn, or the last couple turns?
                    if not bTrade:
                        lostUHV(Civ.BULGARIA, 2)
                    else:
                        bIsAtWar = False
                        for civ in civilizations().take(Civ.BYZANTIUM, Civ.OTTOMAN).alive():
                            if civilization(Civ.BULGARIA).at_war(civ):
                                bIsAtWar = True
                        if bIsAtWar:
                            lostUHV(Civ.BULGARIA, 2)

    # Portugal UHV 2: Do not lose a city before 1640
    elif iPlayer == Civ.PORTUGAL:
        if isPossibleUHV(iPlayer, 1, False):
            # conquered and flipped cities always count
            # for traded cities, there should be a distinction between traded in peace (gift) and traded in ending a war (peace negotiations)
            # instead of that, we check if the civ is at peace when the trade happens
            # TODO#BUG# unfortunately the trade deal just ending a war is taken into account as a peace deal - maybe check if there was a war in this turn, or the last couple turns?
            if not bTrade:
                lostUHV(Civ.PORTUGAL, 1)
            else:
                bIsAtWar = False
                for civ in civilizations().majors().alive():
                    if civilization(Civ.PORTUGAL).at_war(civ):  # HHG: was Civ.BULGARIA (copied from Bulgaria's goal)
                        bIsAtWar = True
                        break
                if bIsAtWar:
                    lostUHV(Civ.PORTUGAL, 1)

    # Norway UHV 1: Going Viking
    elif iNewOwner == Civ.NORWAY and iGameTurn < year(1066) + turns(2):
        # Absinthe: city is already reduced by 1 on city conquest, so city.getPopulation() is one less than the original size (unless it was already 1)
        if bConquest:
            if city.getPopulation() > 1:
                player(Civ.NORWAY).setUHVCounter(
                    0, player(Civ.NORWAY).getUHVCounter(0) + city.getPopulation() + 1
                )
            else:
                player(Civ.NORWAY).setUHVCounter(
                    0, player(Civ.NORWAY).getUHVCounter(0) + city.getPopulation()
                )

    # Poland UHV 3: Construct 3 Catholic and Orthodox Cathedrals, 2 Protestant Cathedrals, and have at least 2 Jewish Quarters in your cities
    elif iNewOwner == Civ.POLAND:
        if isPossibleUHV(iNewOwner, 2, False):
            if city.hasBuilding(
                Wonder.KAZIMIERZ
            ):  # you cannot acquire religious buildings on conquest, only wonders
                iCounter = player(Civ.POLAND).getUHVCounter(2)
                iCathCath = (iCounter / 10000) % 10
                iOrthCath = (iCounter / 1000) % 10
                iProtCath = (iCounter / 100) % 10
                iJewishQu = 99
                iCounter = iJewishQu + 100 * iProtCath + 1000 * iOrthCath + 10000 * iCathCath
                player(Civ.POLAND).setUHVCounter(2, iCounter)
                if (
                    iCathCath >= 3 and iOrthCath >= 3 and iProtCath >= 2 and iJewishQu >= 2
                ):  # HHG: iOrthCath was >= 2 (the build path and the text require 3)
                    wonUHV(Civ.POLAND, 2)

    # Prussia UHV 2: Conquer two cities from each of Austria, Muscovy, Germany, Sweden, France and Spain between 1650 and 1763, if they are still alive
    elif iNewOwner == Civ.PRUSSIA:
        if isPossibleUHV(iNewOwner, 1, False):
            # HHG: + bConquest ("Conquer"; trades and flips counted too)
            if bConquest and owner in tPrussiaDefeat and year(1650) <= iGameTurn <= year(1763):
                lNumConq = []
                iConqRaw = player(Civ.PRUSSIA).getUHVCounter(1)
                bConq = True
                for iI in range(len(tPrussiaDefeat)):
                    lNumConq.append((iConqRaw / pow(10, iI)) % 10)
                    if tPrussiaDefeat[iI] == owner:
                        lNumConq[iI] += 1
                        if lNumConq[iI] > 9:
                            # Prevent overflow
                            lNumConq[iI] = 9
                    if lNumConq[iI] < 2 and gc.getPlayer(tPrussiaDefeat[iI]).isAlive():
                        bConq = False

                if bConq:
                    wonUHV(Civ.PRUSSIA, 1)

                iConqRaw = 0
                for iI in range(len(tPrussiaDefeat)):
                    iConqRaw += lNumConq[iI] * pow(10, iI)
                player(Civ.PRUSSIA).setUHVCounter(1, iConqRaw)


@handler("cityRazed")
def onCityRazed(city, iPlayer):
    # Sweden UHV 2: Raze 5 Catholic cities while being Protestant by 1660
    if iPlayer == Civ.SWEDEN:
        if isPossibleUHV(iPlayer, 1, False):
            if civilization(Civ.SWEDEN).has_state_religion(
                Religion.PROTESTANTISM
            ) and city.isHasReligion(Religion.CATHOLICISM):
                iRazed = player(Civ.SWEDEN).getUHVCounter(1) + 1
                player(Civ.SWEDEN).setUHVCounter(1, iRazed)
                if iRazed >= 5:
                    wonUHV(Civ.SWEDEN, 1)


# HHG: Arabia UHV 1 of a 1200AD start: The Jihad - destroy 25 units of Christian civilizations by 1365 (Crusade of Alexandria)
@handler("combatResult")
def arabia_jihad_1200AD(winning_unit, losing_unit):
    if not gc.getGame().isVictoryValid(7):  # 7 == historical
        return
    if winning_unit.getOwner() != Civ.ARABIA or get_scenario() != Scenario.i1200AD:
        return
    iLoser = losing_unit.getOwner()
    if iLoser < 0 or gc.getPlayer(iLoser).getStateReligion() not in (
        Religion.CATHOLICISM,
        Religion.ORTHODOXY,
        Religion.PROTESTANTISM,
    ):
        return
    if isPossibleUHV(Civ.ARABIA, 0, True):
        iKilled = player(Civ.ARABIA).getUHVCounter(0) + 1
        player(Civ.ARABIA).setUHVCounter(0, iKilled)
        if iKilled >= 25:
            wonUHV(Civ.ARABIA, 0)


@handler("unitPillage")
def onPillageImprovement(pUnit, iImprovement, iRoute, iOwner):
    # Norway UHV 1: Going Viking
    if pUnit.getOwner() == Civ.NORWAY and iRoute == -1 and turn() < year(1066) + turns(2):
        if plot(pUnit).getOwner() != Civ.NORWAY:
            player(Civ.NORWAY).setUHVCounter(0, player(Civ.NORWAY).getUHVCounter(0) + 1)


@handler("techAcquired")
def onTechAcquired(iTech, iTeam, iPlayer):
    if not gc.getGame().isVictoryValid(7):  # 7 == historical
        return

    # England UHV 3: Be the first to enter the Industrial age
    if iTech == Technology.INDUSTRIAL_TECH:
        if isPossibleUHV(Civ.ENGLAND, 2, False):
            if iPlayer == Civ.ENGLAND:
                wonUHV(Civ.ENGLAND, 2)
            else:
                lostUHV(Civ.ENGLAND, 2)


@handler("buildingBuilt")
def onBuildingBuilt(city, building_type):
    if not gc.getGame().isVictoryValid(7):  # 7 == historical
        return

    iPlayer = city.getOwner()  # HHG: was player(city), a CyPlayer object never equal to a Civ (Kiev 1, Poland 3, Cordoba 2, Ottoman 2)
    # HHG: Germany UHV 1 of a 1200AD start: The Imperial Diet - build it by 1495 (Diet of Worms) (lost if another civ builds it first)
    if building_type == Wonder.IMPERIAL_DIET and get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.GERMANY, 0, True):
            if iPlayer == Civ.GERMANY:
                wonUHV(Civ.GERMANY, 0)
            else:
                lostUHV(Civ.GERMANY, 0)

    # Kiev UHV 1: Build 2 Orthodox cathedrals and 8 Orthodox monasteries by 1250
    if iPlayer == Civ.KIEV:
        if isPossibleUHV(iPlayer, 0, False) and get_scenario() != Scenario.i1200AD:  # HHG: 1200AD has its own UHV1
            if building_type in [
                Building.ORTHODOX_MONASTERY,
                Building.ORTHODOX_CATHEDRAL,
            ]:
                iBuildSoFar = player(Civ.KIEV).getUHVCounter(0)
                iCathedralCounter = iBuildSoFar % 100
                iMonasteryCounter = iBuildSoFar / 100
                if building_type == Building.ORTHODOX_MONASTERY:
                    iMonasteryCounter += 1
                else:
                    iCathedralCounter += 1
                if iCathedralCounter >= 2 and iMonasteryCounter >= 8:
                    wonUHV(Civ.KIEV, 0)
                player(Civ.KIEV).setUHVCounter(0, 100 * iMonasteryCounter + iCathedralCounter)

    # Poland UHV 3: Construct 3 Catholic and Orthodox Cathedrals, 2 Protestant Cathedrals, and have at least 2 Jewish Quarters in your cities
    # HHG: Polish UHV3 now uses Wonder Kazimierz with maximum value 99, and all other buildings have boundary checks
    elif iPlayer == Civ.POLAND:
        if isPossibleUHV(iPlayer, 2, False):
            lBuildingList = [
                Building.CATHOLIC_CATHEDRAL,
                Building.ORTHODOX_CATHEDRAL,
                Building.PROTESTANT_CATHEDRAL,
                Building.JEWISH_QUARTER,
                Wonder.KAZIMIERZ,
            ]
            if building_type in lBuildingList:
                iCounter = player(Civ.POLAND).getUHVCounter(2)
                iCathCath = (iCounter / 10000) % 10
                iOrthCath = (iCounter / 1000) % 10
                iProtCath = (iCounter / 100) % 10
                iJewishQu = iCounter % 100
                if building_type == Building.CATHOLIC_CATHEDRAL and iCathCath < 9:
                    iCathCath += 1
                elif building_type == Building.ORTHODOX_CATHEDRAL and iOrthCath < 9:
                    iOrthCath += 1
                elif building_type == Building.PROTESTANT_CATHEDRAL and iProtCath < 9:
                    iProtCath += 1
                elif building_type == Wonder.KAZIMIERZ:
                    iJewishQu = 99
                elif building_type == Building.JEWISH_QUARTER and iJewishQu < 99:
                    iJewishQu += 1
                if iCathCath >= 3 and iOrthCath >= 3 and iProtCath >= 2 and iJewishQu >= 2:
                    wonUHV(Civ.POLAND, 2)
                iCounter = iJewishQu + 100 * iProtCath + 1000 * iOrthCath + 10000 * iCathCath
                player(Civ.POLAND).setUHVCounter(2, iCounter)

    # Cordoba UHV 2: Build the Alhambra, the Gardens of Al-Andalus, and La Mezquita by 1309
    if building_type in tCordobaWonders:
        if isPossibleUHV(Civ.CORDOBA, 1, False):
            if iPlayer == Civ.CORDOBA:
                iWondersBuilt = player(Civ.CORDOBA).getUHVCounter(1)
                player(Civ.CORDOBA).setUHVCounter(1, iWondersBuilt + 1)
                if iWondersBuilt == 2:  # so we already had 2 wonders, and this is the 3rd one
                    wonUHV(Civ.CORDOBA, 1)
            else:
                lostUHV(Civ.CORDOBA, 1)

    # Ottoman UHV 2: Construct the Topkapi Palace, the Blue Mosque, the Selimiye Mosque and the Tomb of Al-Walid by 1616
    if building_type in tOttomanWonders:
        if isPossibleUHV(Civ.OTTOMAN, 1, False):
            if iPlayer == Civ.OTTOMAN:
                iWondersBuilt = player(Civ.OTTOMAN).getUHVCounter(1)
                player(Civ.OTTOMAN).setUHVCounter(1, iWondersBuilt + 1)
                if iWondersBuilt == 3:  # so we already had 3 wonders, and this is the 4th one
                    wonUHV(Civ.OTTOMAN, 1)
            else:
                lostUHV(Civ.OTTOMAN, 1)


@handler("projectBuilt")
def onProjectBuilt(city, project):
    iPlayer = city.getOwner()
    bColony = isProjectAColony(project) and project != Colony.VINLAND  # HHG: Vinland counts only for Norway's UHV1
    # Absinthe: note that getProjectCount (thus getNumRealColonies too) won't count the latest project/colony
    # (which was currently built) if called from this function
    # way more straightforward, and also faster to use the UHVCounters for the UHV checks

    # Venice UHV 3: Be the first to build a Colony from the Age of Discovery (Vinland is from the Viking Age)
    if isPossibleUHV(Civ.VENECIA, 2, False):
        if project != Colony.VINLAND:
            if bColony:
                if iPlayer == Civ.VENECIA:
                    wonUHV(Civ.VENECIA, 2)
                else:
                    lostUHV(Civ.VENECIA, 2)

    # France UHV 3: Build 5 Colonies
    if iPlayer == Civ.FRANCE:
        if isPossibleUHV(iPlayer, 2, False):
            if bColony:
                player(Civ.FRANCE).setUHVCounter(2, player(Civ.FRANCE).getUHVCounter(2) + 1)
                if player(Civ.FRANCE).getUHVCounter(2) >= 5:
                    wonUHV(Civ.FRANCE, 2)

    # England UHV 2: Build 7 Colonies
    elif iPlayer == Civ.ENGLAND:
        if isPossibleUHV(iPlayer, 1, False):
            if bColony:
                player(Civ.ENGLAND).setUHVCounter(1, player(Civ.ENGLAND).getUHVCounter(1) + 1)
                if player(Civ.ENGLAND).getUHVCounter(1) >= 7:
                    wonUHV(Civ.ENGLAND, 1)

    # Spain UHV 2: Have more Colonies than any other nation in 1588 (while having at least 3)
    # this is only for the Main Screen counter
    elif iPlayer == Civ.CASTILE:
        if bColony:  # HHG: only colonies (was every project, also the trading companies)
            player(Civ.CASTILE).setUHVCounter(1, player(Civ.CASTILE).getUHVCounter(1) + 1)

    # Portugal UHV 3: Build 5 Colonies
    elif iPlayer == Civ.PORTUGAL:
        if isPossibleUHV(iPlayer, 2, False):
            if bColony:
                player(Civ.PORTUGAL).setUHVCounter(2, player(Civ.PORTUGAL).getUHVCounter(2) + 1)
                if player(Civ.PORTUGAL).getUHVCounter(2) >= 5:
                    wonUHV(Civ.PORTUGAL, 2)

    # Dutch UHV 2: Build 3 Colonies and complete both Trading Companies
    elif iPlayer == Civ.DUTCH:
        if isPossibleUHV(iPlayer, 1, False):
            if bColony:
                player(Civ.DUTCH).setUHVCounter(1, player(Civ.DUTCH).getUHVCounter(1) + 1)
            if player(Civ.DUTCH).getUHVCounter(1) >= 3:
                iWestCompany = team(Civ.DUTCH).getProjectCount(Project.WEST_INDIA_COMPANY)
                iEastCompany = team(Civ.DUTCH).getProjectCount(Project.EAST_INDIA_COMPANY)
                # if the companies are already built previously, or currently being built (one of them is the current project)
                if project == Project.WEST_INDIA_COMPANY or iWestCompany >= 1:
                    if project == Project.EAST_INDIA_COMPANY or iEastCompany >= 1:
                        wonUHV(Civ.DUTCH, 1)

    # Denmark UHV 3: Build 3 Colonies and complete both Trading Companies
    elif iPlayer == Civ.DENMARK:
        if isPossibleUHV(iPlayer, 2, False):
            if bColony:
                player(Civ.DENMARK).setUHVCounter(2, player(Civ.DENMARK).getUHVCounter(2) + 1)
            if player(Civ.DENMARK).getUHVCounter(2) >= 3:
                iWestCompany = team(Civ.DENMARK).getProjectCount(Project.WEST_INDIA_COMPANY)
                iEastCompany = team(Civ.DENMARK).getProjectCount(Project.EAST_INDIA_COMPANY)
                # if the companies are already built previously, or currently being built (one of them is the current project)
                if project == Project.WEST_INDIA_COMPANY or iWestCompany == 1:
                    if project == Project.EAST_INDIA_COMPANY or iEastCompany == 1:
                        wonUHV(Civ.DENMARK, 2)


def getOwnedLuxes(pPlayer):
    lBonus = [
        Bonus.SHEEP,
        Bonus.DYE,
        Bonus.FUR,
        Bonus.GEMS,
        Bonus.GOLD,
        Bonus.INCENSE,
        Bonus.IVORY,
        Bonus.SILK,
        Bonus.SILVER,
        Bonus.SPICES,
        Bonus.WINE,
        Bonus.HONEY,
        Bonus.WHALE,
        Bonus.AMBER,
        Bonus.COTTON,
        Bonus.COFFEE,
        Bonus.TEA,
        Bonus.TOBACCO,
    ]
    iCount = 0
    for iBonus in lBonus:
        iCount += pPlayer.countOwnedBonuses(iBonus)
    return iCount


def getOwnedGrain(pPlayer):
    iCount = 0
    iCount += pPlayer.countOwnedBonuses(Bonus.WHEAT)
    iCount += pPlayer.countOwnedBonuses(Bonus.BARLEY)
    return iCount


def isProjectAColony(iProject):
    if iProject >= len(Project):
        return True
    else:
        return False


def getNumRealColonies(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    tPlayer = gc.getTeam(pPlayer.getTeam())
    iCount = 0
    for col in Colony:
        if col == Colony.VINLAND:  # HHG: Vinland counts only for Norway's UHV1
            continue
        if tPlayer.getProjectCount(col) > 0:
            iCount += 1
    return iCount


def getTerritoryPercentEurope(iPlayer, bReturnTotal=False):
    iTotal = 0
    iCount = 0
    for plot in plots.all().land().not_provinces(*tOutsideEurope).entities():
        iTotal += 1
        if plot.getOwner() == iPlayer:
            iCount += 1
    if bReturnTotal:
        return iCount, iTotal
    return iCount


def checkByzantium(iGameTurn):

    # HHG: UHV 1 of a 1200AD start: The Palaiologan Renaissance - start a golden age by 1347 (end of the civil war, Black Death)
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.BYZANTIUM, 0, True) and player(Civ.BYZANTIUM).isGoldenAge():
            wonUHV(Civ.BYZANTIUM, 0)
        if iGameTurn == year(1347):
            expireUHV(Civ.BYZANTIUM, 0)

    # UHV 1: Own at least 6 cities in Calabria, Apulia, Dalmatia, Verona, Lombardy, Liguria, Tuscany, Latium, Corsica, Sardinia, Sicily, Tripolitania and Ifriqiya provinces in 632
    elif iGameTurn == year(632):
        if isPossibleUHV(Civ.BYZANTIUM, 0, True):
            iNumCities = 0
            for iProv in tByzantiumControl:
                iNumCities += player(Civ.BYZANTIUM).getProvinceCityCount(iProv)
            if iNumCities >= 6:
                wonUHV(Civ.BYZANTIUM, 0)
            else:
                lostUHV(Civ.BYZANTIUM, 0)

    # UHV 2: Control Constantinople, Thrace, Thessaloniki, Moesia, Macedonia, Serbia, Arberia, Epirus, Thessaly, Morea, Colonea, Antiochia, Charsianon, Cilicia, Armeniakon, Anatolikon, Paphlagonia, Thrakesion and Opsikion in 1282
    # HHG: a 1200AD start checks its own list (the 8 provinces held at the start + Anatolikon, Charsianon and Colonea)
    if iGameTurn == year(1282):  # HHG: was elif (the 1200AD UHV1 branch above runs every turn)
        if isPossibleUHV(Civ.BYZANTIUM, 1, True):
            if checkProvincesStates(Civ.BYZANTIUM, getByzantiumControlII()):
                wonUHV(Civ.BYZANTIUM, 1)
            else:
                lostUHV(Civ.BYZANTIUM, 1)

    # UHV 3: Make Constantinople the largest and most cultured city while being the richest empire in the world in 1453
    elif iGameTurn == year(1453):
        if isPossibleUHV(Civ.BYZANTIUM, 2, True):
            x, y = CIV_CAPITAL_LOCATIONS[Civ.BYZANTIUM]
            iGold = player(Civ.BYZANTIUM).getGold()
            bMost = True
            for iCiv in civilizations().majors().ids():
                if iCiv != Civ.BYZANTIUM and gc.getPlayer(iCiv).isAlive():
                    if gc.getPlayer(iCiv).getGold() > iGold:
                        bMost = False
                        break
            if (
                gc.isLargestCity(x, y)
                and gc.isTopCultureCity(x, y)
                and gc.getMap().plot(x, y).getPlotCity().getOwner() == Civ.BYZANTIUM
                and bMost
            ):
                wonUHV(Civ.BYZANTIUM, 2)
            else:
                lostUHV(Civ.BYZANTIUM, 2)


def checkFrankia(iGameTurn):

    # HHG: UHV 1 of a 1200AD start: The Hundred Years' War - control England's French provinces of ENG1 in 1453
    if get_scenario() == Scenario.i1200AD:
        if iGameTurn == year(1453) and isPossibleUHV(Civ.FRANCE, 0, True):
            if checkProvincesStates(Civ.FRANCE, tFranceControl1200AD):
                wonUHV(Civ.FRANCE, 0)
            else:
                lostUHV(Civ.FRANCE, 0)
    else:
        # UHV 1: Achieve Charlemagne's Empire by 840
        if isPossibleUHV(Civ.FRANCE, 0, True):
            if checkProvincesStates(Civ.FRANCE, tFrankControl):
                wonUHV(Civ.FRANCE, 0)
        if iGameTurn == year(840):
            expireUHV(Civ.FRANCE, 0)

    # UHV 2: Control Jerusalem in 1291
    if iGameTurn == year(1291):
        if isPossibleUHV(Civ.FRANCE, 1, True):
            pJPlot = gc.getMap().plot(*CITIES[City.JERUSALEM])
            if pJPlot.isCity():
                if pJPlot.getPlotCity().getOwner() == Civ.FRANCE:
                    wonUHV(Civ.FRANCE, 1)
                else:
                    lostUHV(Civ.FRANCE, 1)
            else:
                lostUHV(Civ.FRANCE, 1)

    # UHV 3: Build 5 Colonies
    # handled in the onProjectBuilt function


def checkArabia(iGameTurn):

    # HHG: UHV 1 of a 1200AD start (The Jihad) is counted in arabia_jihad_1200AD and expires in 1365
    if get_scenario() == Scenario.i1200AD and iGameTurn == year(1365):
        expireUHV(Civ.ARABIA, 0)

    # UHV 1: Control all territories from Tunisia to Asia Minor in 850
    if iGameTurn == year(850):
        if isPossibleUHV(Civ.ARABIA, 0, True):
            if checkProvincesStates(Civ.ARABIA, tArabiaControlI):
                wonUHV(Civ.ARABIA, 0)
            else:
                lostUHV(Civ.ARABIA, 0)

    # UHV 2: Control the Levant and Egypt in 1291AD while being the most advanced civilization
    elif iGameTurn == year(1291):
        if isPossibleUHV(Civ.ARABIA, 1, True):
            iMostAdvancedCiv = getMostAdvancedCiv()
            if (
                checkProvincesStates(Civ.ARABIA, tArabiaControlII)
                and iMostAdvancedCiv == Civ.ARABIA
            ):
                wonUHV(Civ.ARABIA, 1)
            else:
                lostUHV(Civ.ARABIA, 1)

    # UHV 3: Spread Islam to at least 35% of the population of Europe
    if isPossibleUHV(Civ.ARABIA, 2, True):
        iPerc = gc.getGame().calculateReligionPercent(Religion.ISLAM)
        if iPerc >= 35:
            wonUHV(Civ.ARABIA, 2)


def checkBulgaria(iGameTurn):

    # UHV 1: Conquer Moesia, Thrace, Macedonia, Serbia, Arberia, Thessaloniki and Constantinople by 917
    # HHG: a 1200AD start: Lord of Thrace - Thrace by 1304
    if get_scenario() == Scenario.i1200AD:
        tProvinces, iDeadline = tBulgariaControl1200AD, 1304
    else:
        tProvinces, iDeadline = tBulgariaControl, 917
    if isPossibleUHV(Civ.BULGARIA, 0, True):
        if checkProvincesStates(Civ.BULGARIA, tProvinces):
            wonUHV(Civ.BULGARIA, 0)
    if iGameTurn == year(iDeadline):
        expireUHV(Civ.BULGARIA, 0)

    # UHV 2: Accumulate at least 100 Orthodox Faith Points by 1259
    # HHG: a 1200AD start: The Tarnovo School - an Orthodox cathedral in Tarnovo by 1350
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.BULGARIA, 1, True) and hasTarnovoCathedral():
            wonUHV(Civ.BULGARIA, 1)
        if iGameTurn == year(1350):
            expireUHV(Civ.BULGARIA, 1)
    else:
        if isPossibleUHV(Civ.BULGARIA, 1, True):
            if (
                civilization(Civ.BULGARIA).has_state_religion(Religion.ORTHODOXY)
                and player(Civ.BULGARIA).getFaith() >= getBulgariaFaithTarget()
            ):
                wonUHV(Civ.BULGARIA, 1)
        if iGameTurn == year(1259):
            expireUHV(Civ.BULGARIA, 1)

    # UHV 3: Do not lose a city to Barbarians, Mongols, Byzantines, or Ottomans before 1396
    # Controlled in the onCityAcquired function
    if iGameTurn == year(1396):  # HHG: was elif (chained to the UHV2 deadline line)
        if isPossibleUHV(Civ.BULGARIA, 2, True):
            wonUHV(Civ.BULGARIA, 2)


# HHG: a wonder goal can no longer be won when a goal wonder was built elsewhere before the civ was born (the check in
# onBuildingBuilt runs only for living civs): lost in the first turns after the birth (no own wonder is possible yet)
def loseWonderGoalBuiltBeforeBirth(iCiv, iUHV, lWonders, iGameTurn):
    if iGameTurn > year(civilization(iCiv).date.birth) + turns(2):
        return
    if not isPossibleUHV(iCiv, iUHV, True):
        return
    for iWonder in lWonders:
        iClass = gc.getBuildingInfo(iWonder).getBuildingClassType()
        if gc.getGame().getBuildingClassCreatedCount(iClass) > 0:
            lostUHV(iCiv, iUHV)
            return


def checkCordoba(iGameTurn):
    loseWonderGoalBuiltBeforeBirth(Civ.CORDOBA, 1, tCordobaWonders, iGameTurn)  # HHG

    # UHV 1: Make Cordoba the largest city in the world in 961
    if iGameTurn == year(961):
        if isPossibleUHV(Civ.CORDOBA, 0, True):
            x, y = CIV_CAPITAL_LOCATIONS[Civ.CORDOBA]
            if (
                gc.isLargestCity(x, y)
                and gc.getMap().plot(x, y).getPlotCity().getOwner() == Civ.CORDOBA
            ):
                wonUHV(Civ.CORDOBA, 0)
            else:
                lostUHV(Civ.CORDOBA, 0)

    # UHV 2: Build the Alhambra, the Gardens of Al-Andalus, and La Mezquita by 1309
    # Controlled in the onBuildingBuilt function
    elif iGameTurn == year(1309):
        expireUHV(Civ.CORDOBA, 1)

    # UHV 3: Make sure Islam is present in every city in the Iberian peninsula in 1492
    elif iGameTurn == year(1492):
        if isPossibleUHV(Civ.CORDOBA, 2, True):
            bIslamized = True
            for iProv in tCordobaIslamize:
                if not player(Civ.CORDOBA).provinceIsSpreadReligion(iProv, Religion.ISLAM):
                    bIslamized = False
                    break
            if bIslamized:
                wonUHV(Civ.CORDOBA, 2)
            else:
                lostUHV(Civ.CORDOBA, 2)


def checkNorway(iGameTurn):
    # HHG: UHV 1 of a 1200AD start: The Old Covenant (Haakon IV, 1262) - control Iceland by 1262
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.NORWAY, 0, True) and checkProvincesStates(Civ.NORWAY, tNorwayControl1200AD):
            wonUHV(Civ.NORWAY, 0)
        if iGameTurn == year(1262):
            expireUHV(Civ.NORWAY, 0)
    else:
        # UHV 1: Gain 100 Viking Points and build Vinland by 1066
        # Viking points counted in the onCityAcquired, onPillageImprovement and onCombatResult functions
        if isPossibleUHV(Civ.NORWAY, 0, True):
            if (
                player(Civ.NORWAY).getUHVCounter(0) >= 100
                and team(Civ.NORWAY).getProjectCount(Colony.VINLAND) >= 1
            ):
                wonUHV(Civ.NORWAY, 0)
        if iGameTurn == year(1066):
            expireUHV(Civ.NORWAY, 0)

    # UHV 2: Conquer The Isles, Ireland, Scotland, Normandy, Sicily, Apulia, Calabria and Iceland by 1194
    # HHG: UHV 2 of a 1200AD start: The Double Kingdom - make Sweden your vassal (no deadline)
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.NORWAY, 1, True) and isVassalOf(Civ.SWEDEN, Civ.NORWAY):
            wonUHV(Civ.NORWAY, 1)

    if iGameTurn <= year(1194) and get_scenario() != Scenario.i1200AD:
        if isPossibleUHV(Civ.NORWAY, 1, True):
            if checkProvincesStates(Civ.NORWAY, tNorwayControl):
                wonUHV(Civ.NORWAY, 1)
    if iGameTurn == year(1194):
        expireUHV(Civ.NORWAY, 1)

    # UHV 3: Have a higher score than Sweden, Denmark, Scotland, England, Germany and France in 1320
    elif iGameTurn == year(1320):
        if isPossibleUHV(Civ.NORWAY, 2, True):
            iNorwayRank = gc.getGame().getTeamRank(Civ.NORWAY)
            bIsOnTop = True
            for iTestPlayer in tNorwayOutrank:
                if gc.getGame().getTeamRank(iTestPlayer) < iNorwayRank:
                    bIsOnTop = False
                    break
            if bIsOnTop:
                wonUHV(Civ.NORWAY, 2)
            else:
                lostUHV(Civ.NORWAY, 2)


def checkDenmark(iGameTurn):

    # HHG: UHV 1 of a 1200AD start: The Treaty of Ribe - control Holstein in 1460
    if get_scenario() == Scenario.i1200AD:
        if iGameTurn == year(1460) and isPossibleUHV(Civ.DENMARK, 0, True):
            if checkProvincesStates(Civ.DENMARK, tDenmarkControl1200AD):
                wonUHV(Civ.DENMARK, 0)
            else:
                lostUHV(Civ.DENMARK, 0)

    # UHV 1: Control Denmark, Skaneland, G�taland, Svealand, Mercia, London, Northumbria and East Anglia in 1050
    elif iGameTurn == year(1050):
        if isPossibleUHV(Civ.DENMARK, 0, True):
            if checkProvincesStates(Civ.DENMARK, tDenmarkControlI):
                wonUHV(Civ.DENMARK, 0)
            else:
                lostUHV(Civ.DENMARK, 0)

    # UHV 2: Control Denmark, Norway, Vestfold, Skaneland, G�taland, Svealand, Norrland, Gotland, �sterland, Estonia and Iceland in 1523
    if iGameTurn == year(1523):  # HHG: was elif (keeps UHV2 independent of the UHV1 chain)
        if isPossibleUHV(Civ.DENMARK, 1, True):
            if checkProvincesStates(Civ.DENMARK, tDenmarkControlIII):
                wonUHV(Civ.DENMARK, 1)
            else:
                lostUHV(Civ.DENMARK, 1)

    # UHV 3: Build 3 Colonies and complete both Trading Companies
    # handled in the onProjectBuilt function


def checkVenecia(iGameTurn):

    # UHV 1: Conquer the Adriatic by 1004
    # HHG: a 1200AD start: The Return to Dalmatia (lost to Hungary 1358, Zara bought back 1409, whole coast by 1420) - control Dalmatia by 1420
    if get_scenario() == Scenario.i1200AD:
        tProvinces, iDeadline = tVenetianControl1200AD, 1420
    else:
        tProvinces, iDeadline = tVenetianControl, 1004
    if isPossibleUHV(Civ.VENECIA, 0, True):
        if checkProvincesStates(Civ.VENECIA, tProvinces):
            wonUHV(Civ.VENECIA, 0)
    if iGameTurn == year(iDeadline):
        expireUHV(Civ.VENECIA, 0)

    # UHV 2 of a 1200AD start (HHG): Control Morea and Crete by 1261
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.VENECIA, 1, True):
            if checkProvincesStates(Civ.VENECIA, tVenetianControlII1200AD):
                wonUHV(Civ.VENECIA, 1)
        if iGameTurn == year(1261):
            expireUHV(Civ.VENECIA, 1)

    # UHV 2: Conquer Constantinople, Thessaly, Morea, Crete and Cyprus by 1204
    # HHG: Constantinople is part of the region (was checked separately)
    elif isPossibleUHV(Civ.VENECIA, 1, True):
        if checkProvincesStates(Civ.VENECIA, tVenetianControlII):
            wonUHV(Civ.VENECIA, 1)
    if iGameTurn == year(1204) and get_scenario() != Scenario.i1200AD:  # HHG: 1200AD has its own deadline
        expireUHV(Civ.VENECIA, 1)

    # UHV 3: Be the first to build a Colony from the Age of Discovery
    # UHV 3: Vinland is from the Viking Age, all other Colonies are from the Age of Discovery
    # handled in the onProjectBuilt function


def checkBurgundy(iGameTurn):

    # UHV 1: Produce 12,000 culture points in your cities by 1336
    # The counter should be updated until the deadline for the challenge UHVs, even after UHV completion
    if iGameTurn < year(1336) + turns(2):
        iCulture = (
            player(Civ.BURGUNDY).getUHVCounter(0) + player(Civ.BURGUNDY).countCultureProduced()
        )
        player(Civ.BURGUNDY).setUHVCounter(0, iCulture)
        if isPossibleUHV(Civ.BURGUNDY, 0, True):
            if iCulture >= 12000:
                wonUHV(Civ.BURGUNDY, 0)
    if iGameTurn == year(1336):
        expireUHV(Civ.BURGUNDY, 0)

    # UHV 2: Control Burgundy, Provence, Picardy, Flanders, Champagne and Lorraine in 1376
    elif iGameTurn == year(1376):
        if isPossibleUHV(Civ.BURGUNDY, 1, True):
            if checkProvincesStates(Civ.BURGUNDY, tBurgundyControl):
                wonUHV(Civ.BURGUNDY, 1)
            else:
                lostUHV(Civ.BURGUNDY, 1)

    # UHV 3: Have a higher score than France, England and Germany in 1473
    elif iGameTurn == year(1473):
        if isPossibleUHV(Civ.BURGUNDY, 2, True):
            iBurgundyRank = gc.getGame().getTeamRank(Civ.BURGUNDY)
            bIsOnTop = True
            for iTestPlayer in tBurgundyOutrank:
                if gc.getGame().getTeamRank(iTestPlayer) < iBurgundyRank:
                    bIsOnTop = False
                    break
            if bIsOnTop:
                wonUHV(Civ.BURGUNDY, 2)
            else:
                lostUHV(Civ.BURGUNDY, 2)


def checkGermany(iGameTurn):

    # Old UHVs: Have most Catholic FPs in 1077 (Walk to Canossa)
    # 			Have 3 vassals

    # HHG: UHV 1 of a 1200AD start (The Imperial Diet) is decided in onBuildingBuilt and expires in 1495
    if get_scenario() == Scenario.i1200AD and iGameTurn == year(1495):
        expireUHV(Civ.GERMANY, 0)

    # UHV 1: Control Lorraine, Swabia, Saxony, Bavaria, Franconia, Brandenburg, Holstein, Lombardy, Liguria and Tuscany in 1167
    if iGameTurn == year(1167):
        if isPossibleUHV(Civ.GERMANY, 0, True):
            if checkProvincesStates(Civ.GERMANY, tGermanyControl):
                wonUHV(Civ.GERMANY, 0)
            else:
                lostUHV(Civ.GERMANY, 0)

    # UHV 2: Start the Reformation (Found Protestantism)
    # Controlled in the onReligionFounded function

    # UHV 3: Control Swabia, Saxony, Bavaria, Franconia, Brandenburg, Holstein, Flanders, Pomerania, Silesia, Bohemia, Moravia and Austria in 1648
    elif iGameTurn == year(1648):
        if isPossibleUHV(Civ.GERMANY, 2, True):
            if checkProvincesStates(Civ.GERMANY, tGermanyControlII):
                wonUHV(Civ.GERMANY, 2)
            else:
                lostUHV(Civ.GERMANY, 2)


def checkNovgorod(iGameTurn):

    # UHV 1: Control Novgorod, Karelia, Estonia, Livonia, Rostov, Vologda and Osterland in 1284
    if iGameTurn == year(1284):
        if isPossibleUHV(Civ.NOVGOROD, 0, True):
            if checkProvincesStates(Civ.NOVGOROD, tNovgorodControl):
                wonUHV(Civ.NOVGOROD, 0)
            else:
                lostUHV(Civ.NOVGOROD, 0)

    # UHV 2: Control eleven sources of fur by 1397
    if isPossibleUHV(Civ.NOVGOROD, 1, True):
        if player(Civ.NOVGOROD).countCultBorderBonuses(Bonus.FUR) >= 11:
            wonUHV(Civ.NOVGOROD, 1)
    if iGameTurn == year(1397):
        expireUHV(Civ.NOVGOROD, 1)

    # UHV 3: Control the province of Moscow or have Muscovy as a vassal in 1478
    if iGameTurn == year(1478):
        if isPossibleUHV(Civ.NOVGOROD, 2, True):
            if (
                player(Civ.NOVGOROD).getProvinceCurrentState(Province.MOSCOW)
                >= ProvinceStatus.CONQUER
            ):
                wonUHV(Civ.NOVGOROD, 2)
            elif civilization(Civ.MOSCOW).is_alive() and civilization(Civ.MOSCOW).is_vassal(
                Civ.NOVGOROD
            ):
                wonUHV(Civ.NOVGOROD, 2)
            else:
                lostUHV(Civ.NOVGOROD, 2)


def getByzantiumControlII():
    # HHG: the province list of Byzantium's UHV2 for the scenario
    if get_scenario() == Scenario.i1200AD:
        return tByzantiumControlII1200AD
    return tByzantiumControlII


def isVassalOf(iVassal, iMaster):
    # HHG: iVassal is alive and a vassal of iMaster (Norway's 1200AD UHV2)
    pVassal = gc.getPlayer(iVassal)
    return pVassal.isAlive() and gc.getTeam(pVassal.getTeam()).isVassal(gc.getPlayer(iMaster).getTeam())


def getBulgariaFaithTarget():
    # HHG: UHV2 faith points of a 500AD start (a 1200AD start has The Tarnovo School instead)
    return 100


def hasTarnovoCathedral():
    # HHG: Bulgaria owns Tarnovo and it has an Orthodox cathedral (1200AD UHV2)
    pPlot = gc.getMap().plot(tTarnovo[0], tTarnovo[1])
    if not pPlot.isCity() or pPlot.getPlotCity().getOwner() != Civ.BULGARIA:
        return False
    return pPlot.getPlotCity().hasBuilding(Building.ORTHODOX_CATHEDRAL)


def getNumControlledProvinces(iCiv):
    # HHG: provinces the civ controls (ProvinceStatus.CONQUER or better: its city there and nobody else's, or all tiles)
    iCount = 0
    for iProv in Province:
        if player(iCiv).getProvinceCurrentState(iProv) >= ProvinceStatus.CONQUER:
            iCount += 1
    return iCount


def getNumSettledTheologiansInKyiv():
    # HHG: Great Theologians settled in Kyiv while Kiev owns it (1200AD UHV1)
    tKyiv = civilization(Civ.KIEV).location.capital
    pPlot = gc.getMap().plot(tKyiv[0], tKyiv[1])
    if not pPlot.isCity() or pPlot.getPlotCity().getOwner() != Civ.KIEV:
        return 0
    return pPlot.getPlotCity().getFreeSpecialistCount(Specialist.GREAT_PROPHET)


def checkKiev(iGameTurn):

    # UHV 1: Build 2 Orthodox cathedrals and 8 Orthodox monasteries by 1250
    # Controlled in the onBuildingBuilt function
    # HHG: a 1200AD start has its own UHV1 without a deadline: settle 2 Great Theologians in Kyiv
    if get_scenario() == Scenario.i1200AD:
        if isPossibleUHV(Civ.KIEV, 0, True) and getNumSettledTheologiansInKyiv() >= 2:
            wonUHV(Civ.KIEV, 0)
    elif iGameTurn == year(1250) + turns(1):
        expireUHV(Civ.KIEV, 0)

    # UHV 2: Control 10 provinces out of Kiev, Podolia, Pereyaslavl, Sloboda, Chernigov, Volhynia, Minsk, Polotsk, Smolensk, Moscow, Murom, Rostov, Novgorod and Vologda in 1288
    # HHG: 1200AD start - The Mongol Storm: control 6 provinces in 1362 (after the Mongol waves of 1236-1288)
    if get_scenario() == Scenario.i1200AD:  # HHG: not elif - the 1200AD UHV1 branch above runs every turn
        if iGameTurn == year(1362) and isPossibleUHV(Civ.KIEV, 1, True):
            if getNumControlledProvinces(Civ.KIEV) >= 6:
                wonUHV(Civ.KIEV, 1)
            else:
                lostUHV(Civ.KIEV, 1)
    elif iGameTurn == year(1288):
        if isPossibleUHV(Civ.KIEV, 1, True):
            iConq = 0
            for iProv in tKievControl:
                if player(Civ.KIEV).getProvinceCurrentState(iProv) >= ProvinceStatus.CONQUER:
                    iConq += 1
            if iConq >= 10:
                wonUHV(Civ.KIEV, 1)
            else:
                lostUHV(Civ.KIEV, 1)

    # UHV 3: Produce 25000 food by 1300
    # The counter should be updated until the deadline for the challenge UHVs, even after UHV completion
    if iGameTurn < year(1300) + turns(2):
        iFood = player(Civ.KIEV).getUHVCounter(2) + player(Civ.KIEV).calculateTotalYield(
            YieldTypes.YIELD_FOOD
        )
        player(Civ.KIEV).setUHVCounter(2, iFood)
        if isPossibleUHV(Civ.KIEV, 2, True):
            if iFood >= 25000:  # HHG: was > (the goal says 25000)
                wonUHV(Civ.KIEV, 2)
    if iGameTurn == year(1300):
        expireUHV(Civ.KIEV, 2)


def checkHungary(iGameTurn):

    # UHV 1: Control Austria, Carinthia, Moravia, Silesia, Bohemia, Dalmatia, Bosnia, Banat, Wallachia and Moldova in 1490
    if iGameTurn == year(1490):
        if isPossibleUHV(Civ.HUNGARY, 0, True):
            if checkProvincesStates(Civ.HUNGARY, tHungaryControl):
                wonUHV(Civ.HUNGARY, 0)
            else:
                lostUHV(Civ.HUNGARY, 0)

    # UHV 2: Allow no Ottoman cities in Europe in 1541
    elif iGameTurn == year(1541):
        if isPossibleUHV(Civ.HUNGARY, 1, True):
            bClean = True
            if civilization(Civ.OTTOMAN).is_alive():
                for iProv in tHungaryControlII:
                    if player(Civ.OTTOMAN).getProvinceCityCount(iProv) > 0:
                        bClean = False
                        break
            if bClean:
                wonUHV(Civ.HUNGARY, 1)
            else:
                lostUHV(Civ.HUNGARY, 1)

    # UHV 3: Be the first to adopt Free Religion
    if isPossibleUHV(Civ.HUNGARY, 2, True):
        iReligiousCivic = player(Civ.HUNGARY).getCivics(4)
        if iReligiousCivic == Civic.FREE_RELIGION:
            wonUHV(Civ.HUNGARY, 2)
        else:
            for iPlayer in civilizations().majors().ids():
                pPlayer = gc.getPlayer(iPlayer)
                if pPlayer.isAlive() and pPlayer.getCivics(4) == Civic.FREE_RELIGION:
                    lostUHV(Civ.HUNGARY, 2)


def checkSpain(iGameTurn):

    # UHV 1: Reconquista (make sure Catholicism is the only religion present in every city in the Iberian peninsula in 1492)
    if iGameTurn == year(1492):
        if isPossibleUHV(Civ.CASTILE, 0, True):
            bConverted = True
            for iProv in tSpainConvert:
                if not player(Civ.CASTILE).provinceIsConvertReligion(iProv, Religion.CATHOLICISM):
                    bConverted = False
                    break
            if bConverted:
                wonUHV(Civ.CASTILE, 0)
            else:
                lostUHV(Civ.CASTILE, 0)

    # UHV 2: Have more Colonies than any other nation in 1588, while having at least 3
    elif iGameTurn == year(1588):
        if isPossibleUHV(Civ.CASTILE, 1, True):
            bMost = True
            iSpainColonies = getNumRealColonies(Civ.CASTILE)
            for iPlayer in civilizations().majors().ids():
                if iPlayer != Civ.CASTILE:
                    pPlayer = gc.getPlayer(iPlayer)
                    if pPlayer.isAlive() and getNumRealColonies(iPlayer) >= iSpainColonies:
                        bMost = False
            if bMost and iSpainColonies >= 3:
                wonUHV(Civ.CASTILE, 1)
            else:
                lostUHV(Civ.CASTILE, 1)

    # UHV 3: Ensure that Catholic nations have more population and more land than any other religion in 1648
    elif iGameTurn == year(1648):
        if isPossibleUHV(Civ.CASTILE, 2, True):
            if player(Civ.CASTILE).getStateReligion() != Religion.CATHOLICISM:
                lostUHV(Civ.CASTILE, 2)
            else:
                lLand = [0, 0, 0, 0, 0, 0]  # Prot, Islam, Cath, Orth, Jew, Pagan
                lPop = [0, 0, 0, 0, 0, 0]
                for iPlayer in civilizations().majors().ids():
                    pPlayer = gc.getPlayer(iPlayer)
                    iStateReligion = pPlayer.getStateReligion()
                    if iStateReligion > -1:
                        lLand[iStateReligion] += pPlayer.getTotalLand()
                        lPop[iStateReligion] += pPlayer.getTotalPopulation()
                    else:
                        lLand[5] += pPlayer.getTotalLand()
                        lPop[5] += pPlayer.getTotalPopulation()
                # The Barbarian civ counts as Pagan, Independent cities are included separately, based on the religion of the population
                lLand[5] += civilizations().barbarian().unwrap().player.getTotalLand()
                lPop[5] += civilizations().barbarian().unwrap().player.getTotalPopulation()
                for iIndyCiv in [
                    Civ.INDEPENDENT,
                    Civ.INDEPENDENT_2,
                    Civ.INDEPENDENT_3,
                    Civ.INDEPENDENT_4,
                ]:
                    for pCity in cities.owner(iIndyCiv).entities():
                        pIndyCiv = gc.getPlayer(iIndyCiv)
                        iAverageCityLand = pIndyCiv.getTotalLand() / pIndyCiv.getNumCities()
                        if pCity.getReligionCount() == 0:
                            lLand[5] += iAverageCityLand
                            lPop[5] += pCity.getPopulation()
                        else:
                            for iReligion in range(len(Religion)):
                                if pCity.isHasReligion(iReligion):
                                    lLand[iReligion] += iAverageCityLand / pCity.getReligionCount()
                                    lPop[iReligion] += (
                                        pCity.getPopulation() / pCity.getReligionCount()
                                    )

                iCathLand = lLand[Religion.CATHOLICISM]
                iCathPop = lPop[Religion.CATHOLICISM]

                bWon = True
                for iReligion in range(len(Religion) + 1):
                    if iReligion != Religion.CATHOLICISM:
                        if lLand[iReligion] >= iCathLand:
                            bWon = False
                            break
                        if lPop[iReligion] >= iCathPop:
                            bWon = False
                            break

                if bWon:
                    wonUHV(Civ.CASTILE, 2)
                else:
                    lostUHV(Civ.CASTILE, 2)


# HHG: Scotland UHV2 attitude points of this turn (moved out of checkScotland unchanged, also read by the Victory screen)
def getScotlandAttitudeGain():
    if not civilization(Civ.FRANCE).is_alive():
        return 0
    # Being at war with France gives a big penalty (and ignores most bonuses!)
    if civilization(Civ.SCOTLAND).at_war(Civ.FRANCE):
        iScore = -10
    else:
        # -1 for Furious 0 for Annoyed 1 for Cautious 2 for Pleased 3 for Friendly
        iScore = player(Civ.FRANCE).AI_getAttitude(Civ.SCOTLAND) - 1
        # Agreements
        if team(Civ.FRANCE).isOpenBorders(Civ.SCOTLAND):
            iScore += 1
        if team(Civ.FRANCE).isDefensivePact(Civ.SCOTLAND):
            iScore += 2
        # Imports/Exports
        iTrades = 0
        iTrades += player(Civ.SCOTLAND).getNumTradeBonusImports(Civ.FRANCE)
        iTrades += player(Civ.FRANCE).getNumTradeBonusImports(Civ.SCOTLAND)
        iScore += iTrades / 2
        # Common Wars
        for iEnemy in civilizations().majors().ids():
            if iEnemy in [Civ.SCOTLAND, Civ.FRANCE]:
                continue
            # HHG: living enemies only (the war state with a destroyed civ is never cleared)
            if (
                gc.getPlayer(iEnemy).isAlive()
                and team(Civ.FRANCE).isAtWar(iEnemy)
                and team(Civ.SCOTLAND).isAtWar(iEnemy)
            ):
                iScore += 2
    # Different religion from France also gives a penalty, same religion gives a bonus (but only if both have a state religion)
    if (
        civilization(Civ.SCOTLAND).has_a_state_religion()
        and civilization(Civ.FRANCE).has_a_state_religion()
    ):
        if (
            civilization(Civ.SCOTLAND).state_religion()
            != civilization(Civ.FRANCE).state_religion()
        ):
            iScore -= 3
        elif (
            civilization(Civ.SCOTLAND).state_religion()
            == civilization(Civ.FRANCE).state_religion()
        ):
            iScore += 1
    return iScore


def checkScotland(iGameTurn):

    # UHV 1: Have 10 Forts and 4 Castles by 1296
    if isPossibleUHV(Civ.SCOTLAND, 0, True):
        iForts = player(Civ.SCOTLAND).getImprovementCount(Improvement.FORT)
        iCastles = player(Civ.SCOTLAND).countNumBuildings(Building.CASTLE)
        if iForts >= 10 and iCastles >= 4:
            wonUHV(Civ.SCOTLAND, 0)
    if iGameTurn == year(1296):
        expireUHV(Civ.SCOTLAND, 0)

    # UHV 2: Have 1500 Attitude Points with France by 1560 (Attitude Points are added every turn depending on your relations)
    if isPossibleUHV(Civ.SCOTLAND, 1, True):
        if civilization(Civ.FRANCE).is_alive():
            iScore = getScotlandAttitudeGain()
            iOldScore = player(Civ.SCOTLAND).getUHVCounter(1)
            iNewScore = iOldScore + iScore
            player(Civ.SCOTLAND).setUHVCounter(1, iNewScore)
            if iNewScore >= 1500:
                wonUHV(Civ.SCOTLAND, 1)
    if iGameTurn == year(1560):
        expireUHV(Civ.SCOTLAND, 1)

    # UHV 3: Control Scotland, The Isles, Ireland, Wales, Brittany and Galicia in 1700
    elif iGameTurn == year(1700):
        if isPossibleUHV(Civ.SCOTLAND, 2, True):
            if checkProvincesStates(Civ.SCOTLAND, tScotlandControl):
                wonUHV(Civ.SCOTLAND, 2)
            else:
                lostUHV(Civ.SCOTLAND, 2)


def checkPoland(iGameTurn):

    # Old UHVs: Don't lose cities until 1772 or conquer Russia until 1772
    # 			Vassalize Russia, Germany and Austria

    # UHV 1: Food production between 1500 and 1520
    if year(1500) <= iGameTurn <= year(1520):
        if isPossibleUHV(Civ.POLAND, 0, True):
            iAgriculturePolish = player(Civ.POLAND).calculateTotalYield(YieldTypes.YIELD_FOOD)
            bFood = True
            for iPlayer in civilizations().majors().ids():
                if (
                    gc.getPlayer(iPlayer).calculateTotalYield(YieldTypes.YIELD_FOOD)
                    > iAgriculturePolish
                ):
                    bFood = False
                    break
            if bFood:
                wonUHV(Civ.POLAND, 0)
    if iGameTurn == year(1520) + turns(1):
        expireUHV(Civ.POLAND, 0)

    # UHV 2: Own at least 12 cities in the given provinces in 1569
    elif iGameTurn == year(1569):
        if isPossibleUHV(Civ.POLAND, 1, True):
            iNumCities = 0
            for iProv in tPolishControl:
                iNumCities += player(Civ.POLAND).getProvinceCityCount(iProv)
            if iNumCities >= 12:
                wonUHV(Civ.POLAND, 1)
            else:
                lostUHV(Civ.POLAND, 1)

    # UHV 3: Construct 3 Catholic and Orthodox Cathedrals, 2 Protestant Cathedrals, and have at least 2 Jewish Quarters in your cities
    # Controlled in the onBuildingBuilt and onCityAcquired functions


def checkGenoa(iGameTurn):

    # UHV 1: Control Corsica, Sardinia, Crete, Rhodes, Thrakesion, Cyprus and Crimea in 1400
    if iGameTurn == year(1400):
        if isPossibleUHV(Civ.GENOA, 0, True):
            if checkProvincesStates(Civ.GENOA, tGenoaControl):
                wonUHV(Civ.GENOA, 0)
            else:
                lostUHV(Civ.GENOA, 0)

    # UHV 2: Have the largest total amount of commerce from foreign Trade Route Exports and Imports in 1566
    # UHV 2: Export is based on your cities' trade routes with foreign cities, import is based on foreign cities' trade routes with your cities
    elif iGameTurn == year(1566):
        if isPossibleUHV(Civ.GENOA, 1, True):
            iGenoaTrade = player(Civ.GENOA).calculateTotalImports(
                YieldTypes.YIELD_COMMERCE
            ) + player(Civ.GENOA).calculateTotalExports(YieldTypes.YIELD_COMMERCE)
            bLargest = True
            for iPlayer in civilizations().majors().ids():
                if iPlayer != Civ.GENOA:
                    pPlayer = gc.getPlayer(iPlayer)
                    if (
                        pPlayer.calculateTotalImports(YieldTypes.YIELD_COMMERCE)
                        + pPlayer.calculateTotalExports(YieldTypes.YIELD_COMMERCE)
                        > iGenoaTrade
                    ):
                        bLargest = False
                        break
            if bLargest:
                wonUHV(Civ.GENOA, 1)
            else:
                lostUHV(Civ.GENOA, 1)

    # UHV 3: Have 8 Banks and own all Bank of St. George cities in 1625
    elif iGameTurn == year(1625):
        if isPossibleUHV(Civ.GENOA, 2, True):
            iBanks = 0
            for city in cities.owner(Civ.GENOA).entities():
                if (
                    city.getNumRealBuilding(Building.BANK) > 0
                    or city.getNumRealBuilding(Building.GENOA_BANK) > 0
                    or city.getNumRealBuilding(Building.ENGLISH_ROYAL_EXCHANGE) > 0
                ):
                    iBanks += 1
            iCompanyCities = player(Civ.GENOA).countCorporations(Company.ST_GEORGE)
            if iBanks >= 8 and iCompanyCities == companies[Company.ST_GEORGE].limit:
                wonUHV(Civ.GENOA, 2)
            else:
                lostUHV(Civ.GENOA, 2)


def checkMorocco(iGameTurn):

    # UHV 1: Control Morocco, Marrakesh, Fez, Tetouan, Oran, Algiers, Ifriqiya, Andalusia, Valencia and the Balearic Islands in 1248
    if iGameTurn == year(1248):
        if isPossibleUHV(Civ.MOROCCO, 0, True):
            if checkProvincesStates(Civ.MOROCCO, tMoroccoControl):
                wonUHV(Civ.MOROCCO, 0)
            else:
                lostUHV(Civ.MOROCCO, 0)

    # UHV 2: Have 5000 culture in each of three cities in 1465
    elif iGameTurn == year(1465):
        if isPossibleUHV(Civ.MOROCCO, 1, True):
            iGoodCities = 0
            for city in cities.owner(Civ.MOROCCO).entities():
                if city.getCulture(Civ.MOROCCO) >= 5000:
                    iGoodCities += 1
            if iGoodCities >= 3:
                wonUHV(Civ.MOROCCO, 1)
            else:
                lostUHV(Civ.MOROCCO, 1)

    # UHV 3: Destroy or vassalize Portugal, Spain, and Aragon by 1578
    if year(1164) <= iGameTurn <= year(1578):
        if isPossibleUHV(Civ.MOROCCO, 2, True):
            bConq = True
            if (
                (
                    civilization(Civ.CASTILE).is_alive()
                    and not civilization(Civ.CASTILE).is_vassal(Civ.MOROCCO)
                )
                or (
                    civilization(Civ.PORTUGAL).is_alive()
                    and not civilization(Civ.PORTUGAL).is_vassal(Civ.MOROCCO)
                )
                or (
                    civilization(Civ.ARAGON).is_alive()
                    and not civilization(Civ.ARAGON).is_vassal(Civ.MOROCCO)
                )
            ):
                bConq = False

            if bConq:
                wonUHV(Civ.MOROCCO, 2)
    if iGameTurn == year(1578) + turns(1):
        expireUHV(Civ.MOROCCO, 2)


def checkEngland(iGameTurn):

    # UHV 1: Control London, Wessex, East Anglia, Mercia, Northumbria, Scotland, Wales, Ireland, Normandy, Picardy, Bretagne, Il-de-France, Aquitania and Orleans in 1452
    if iGameTurn == year(1452):
        if isPossibleUHV(Civ.ENGLAND, 0, True):
            if checkProvincesStates(Civ.ENGLAND, tEnglandControl):
                wonUHV(Civ.ENGLAND, 0)
            else:
                lostUHV(Civ.ENGLAND, 0)

    # UHV 2: Build 7 Colonies
    # Controlled in the onProjectBuilt function

    # UHV 3: Be the first to enter the Industrial age
    # Controlled in the onTechAcquired function


def checkPortugal(iGameTurn):

    # UHV 1: Settle 3 cities on the Azores, Canaries and Madeira and 2 in Morocco, Tetouan and Oran
    # Controlled in the onCityBuilt function

    # UHV 2: Do not lose a city before 1640
    # Controlled in the onCityAcquired function
    if iGameTurn == year(1640):
        if isPossibleUHV(Civ.PORTUGAL, 1, True):
            wonUHV(Civ.PORTUGAL, 1)

    # UHV 3: Build 5 Colonies
    # Controlled in the onProjectBuilt function


def checkAragon(iGameTurn):

    # UHV 1: Control Catalonia, Valencia, Balears and Sicily in 1282
    if iGameTurn == year(1282):
        if isPossibleUHV(Civ.ARAGON, 0, True):
            if checkProvincesStates(Civ.ARAGON, tAragonControlI):
                wonUHV(Civ.ARAGON, 0)
            else:
                lostUHV(Civ.ARAGON, 0)

    # UHV 2: Have 12 Consulates of the Sea and 30 Trade Ships in 1444
    # UHV 2: Ships with at least one cargo space count as Trade Ships
    elif iGameTurn == year(1444):
        if isPossibleUHV(Civ.ARAGON, 1, True):
            iPorts = player(Civ.ARAGON).countNumBuildings(Building.ARAGON_SEAPORT)
            iCargoShips = getNumberCargoShips(Civ.ARAGON)
            if iPorts >= 12 and iCargoShips >= 30:
                wonUHV(Civ.ARAGON, 1)
            else:
                lostUHV(Civ.ARAGON, 1)

    # UHV 3: Control Catalonia, Valencia, Aragon, Balears, Corsica, Sardinia, Sicily, Calabria, Apulia, Provence and Thessaly in 1474
    elif iGameTurn == year(1474):
        if isPossibleUHV(Civ.ARAGON, 2, True):
            if checkProvincesStates(Civ.ARAGON, tAragonControlII):
                wonUHV(Civ.ARAGON, 2)
            else:
                lostUHV(Civ.ARAGON, 2)


def checkPrussia(iGameTurn):

    # UHV 1: Control Prussia, Suvalkija, Lithuania, Livonia, Estonia, and Pomerania in 1410
    if iGameTurn == year(1410):
        if isPossibleUHV(Civ.PRUSSIA, 0, True):
            if checkProvincesStates(Civ.PRUSSIA, tPrussiaControlI):
                wonUHV(Civ.PRUSSIA, 0)
            else:
                lostUHV(Civ.PRUSSIA, 0)

    # UHV 2: Conquer two cities from each of Austria, Muscovy, Germany, Sweden, France and Spain between 1650 and 1763, if they are still alive
    # Controlled in the onCityAcquired function
    # HHG: also each turn of the period from the stored counter, so a rival that dies instead of losing its second city
    # completes the goal too (it was judged only on a Prussian conquest)
    if year(1650) <= iGameTurn <= year(1763) and isPossibleUHV(Civ.PRUSSIA, 1, True):
        iConqRaw = player(Civ.PRUSSIA).getUHVCounter(1)
        bConq = True
        for iI in range(len(tPrussiaDefeat)):
            if (iConqRaw / pow(10, iI)) % 10 < 2 and gc.getPlayer(tPrussiaDefeat[iI]).isAlive():
                bConq = False
                break
        if bConq:
            wonUHV(Civ.PRUSSIA, 1)
    if iGameTurn == year(1763) + turns(1):
        expireUHV(Civ.PRUSSIA, 1)

    # UHV 3: Settle a total of 15 Great People in your capital
    # UHV 3: Great People can be settled in any combination, Great Generals included
    if isPossibleUHV(Civ.PRUSSIA, 2, True):
        pCapital = player(Civ.PRUSSIA).getCapitalCity()
        iGPStart = gc.getInfoTypeForString("SPECIALIST_GREAT_PRIEST")
        iGPEnd = gc.getInfoTypeForString("SPECIALIST_GREAT_SPY")
        iGPeople = 0
        for iType in range(iGPStart, iGPEnd + 1):
            iGPeople += pCapital.getFreeSpecialistCount(iType)
        if iGPeople >= 15:
            wonUHV(Civ.PRUSSIA, 2)


def checkLithuania(iGameTurn):

    # UHV 1: Accumulate 2500 Culture points without declaring a state religion before 1386
    # The counter should be updated until the deadline for the challenge UHVs, even after UHV completion
    if iGameTurn < year(1386) + turns(2):
        iCulture = (
            player(Civ.LITHUANIA).getUHVCounter(0) + player(Civ.LITHUANIA).countCultureProduced()
        )
        player(Civ.LITHUANIA).setUHVCounter(0, iCulture)
        if isPossibleUHV(Civ.LITHUANIA, 0, True):
            if civilization(Civ.LITHUANIA).has_a_state_religion():
                lostUHV(Civ.LITHUANIA, 0)
            else:
                if iCulture >= 2500:
                    wonUHV(Civ.LITHUANIA, 0)
    if iGameTurn == year(1386):
        expireUHV(Civ.LITHUANIA, 0)

    # UHV 2: Control the most territory in Europe in 1430
    elif iGameTurn == year(1430):
        if isPossibleUHV(Civ.LITHUANIA, 1, True):
            bMost = True
            iCount = getTerritoryPercentEurope(Civ.LITHUANIA)
            for iOtherPlayer in civilizations().majors().ids():
                if not gc.getPlayer(iOtherPlayer).isAlive() or iOtherPlayer == Civ.LITHUANIA:
                    continue
                iOtherCount = getTerritoryPercentEurope(iOtherPlayer)
                if iOtherCount >= iCount:
                    bMost = False
                    break
            if bMost:
                wonUHV(Civ.LITHUANIA, 1)
            else:
                lostUHV(Civ.LITHUANIA, 1)

    # UHV 3: Destroy or Vassalize Muscovy, Novgorod and Prussia by 1795
    if year(1380) <= iGameTurn <= year(1795):
        if isPossibleUHV(Civ.LITHUANIA, 2, True):
            bConq = True
            if (
                (
                    civilization(Civ.MOSCOW).is_alive()
                    and not civilization(Civ.MOSCOW).is_vassal(Civ.LITHUANIA)
                )
                or (
                    civilization(Civ.NOVGOROD).is_alive()
                    and not civilization(Civ.NOVGOROD).is_vassal(Civ.LITHUANIA)
                )
                or (
                    civilization(Civ.PRUSSIA).is_alive()
                    and not civilization(Civ.PRUSSIA).is_vassal(Civ.LITHUANIA)
                )
            ):
                bConq = False

            if bConq:
                wonUHV(Civ.LITHUANIA, 2)
    if iGameTurn == year(1795) + turns(1):
        expireUHV(Civ.LITHUANIA, 2)


def checkAustria(iGameTurn):

    # UHV 1: Control all of medieval Austria, Hungary and Bohemia in 1617
    if iGameTurn == year(1617):
        if isPossibleUHV(Civ.AUSTRIA, 0, True):
            if checkProvincesStates(Civ.AUSTRIA, tAustriaControl):
                wonUHV(Civ.AUSTRIA, 0)
            else:
                lostUHV(Civ.AUSTRIA, 0)

    # UHV 2: Have 3 vassals in 1700
    elif iGameTurn == year(1700):
        if isPossibleUHV(Civ.AUSTRIA, 1, True):
            iCount = 0
            for iPlayer in civilizations().majors().ids():
                if iPlayer == Civ.AUSTRIA:
                    continue
                pPlayer = gc.getPlayer(iPlayer)
                if pPlayer.isAlive():
                    if gc.getTeam(pPlayer.getTeam()).isVassal(team(Civ.AUSTRIA).getID()):
                        iCount += 1
            if iCount >= 3:
                wonUHV(Civ.AUSTRIA, 1)
            else:
                lostUHV(Civ.AUSTRIA, 1)

    # UHV 3: Have the highest score in 1780
    elif iGameTurn == year(1780):
        if isPossibleUHV(Civ.AUSTRIA, 2, True):
            if gc.getGame().getTeamRank(Civ.AUSTRIA) == 0:
                wonUHV(Civ.AUSTRIA, 2)
            else:
                lostUHV(Civ.AUSTRIA, 2)


def checkTurkey(iGameTurn):
    loseWonderGoalBuiltBeforeBirth(Civ.OTTOMAN, 1, tOttomanWonders, iGameTurn)  # HHG

    # UHV 1: Control Constantinople, the Balkans, Anatolia, the Levant and Egypt in 1517
    if iGameTurn == year(1517):
        if isPossibleUHV(Civ.OTTOMAN, 0, True):
            if checkProvincesStates(Civ.OTTOMAN, tOttomanControlI):
                wonUHV(Civ.OTTOMAN, 0)
            else:
                lostUHV(Civ.OTTOMAN, 0)

    # UHV 2: Construct the Topkapi Palace, the Blue Mosque, the Selimiye Mosque and the Tomb of Al-Walid by 1616
    # Controlled in the onBuildingBuilt function
    elif iGameTurn == year(1616):
        expireUHV(Civ.OTTOMAN, 1)

    # UHV 3: Conquer Austria, Pannonia and Lesser Poland by 1683
    if isPossibleUHV(Civ.OTTOMAN, 2, True):
        if checkProvincesStates(Civ.OTTOMAN, tOttomanControlII):
            wonUHV(Civ.OTTOMAN, 2)
    if iGameTurn == year(1683):
        expireUHV(Civ.OTTOMAN, 2)


def checkMoscow(iGameTurn):

    # UHV 1: Free Eastern Europe from the Mongols (Make sure there are no Mongol (or any other Barbarian) cities in Russia and Ukraine in 1482)
    if iGameTurn == year(1482):
        if isPossibleUHV(Civ.MOSCOW, 0, True):
            bClean = True
            for iProv in tMoscowControl:
                if civilizations().barbarian().unwrap().player.getProvinceCityCount(iProv) > 0:
                    bClean = False
                    break
            if bClean:
                wonUHV(Civ.MOSCOW, 0)
            else:
                lostUHV(Civ.MOSCOW, 0)

    # UHV 2: Control at least 25% of Europe
    if isPossibleUHV(Civ.MOSCOW, 1, True):
        totalLand = gc.getMap().getLandPlots()
        RussianLand = player(Civ.MOSCOW).getTotalLand()
        if totalLand > 0:
            landPercent = (RussianLand * 100.0) / totalLand
        else:
            landPercent = 0.0
        if landPercent >= 25:
            wonUHV(Civ.MOSCOW, 1)

    # UHV 3: Get into warm waters (Conquer Constantinople or control an Atlantic Access resource)
    if isPossibleUHV(Civ.MOSCOW, 2, True):
        if player(Civ.MOSCOW).countCultBorderBonuses(Bonus.ACCESS) > 0:
            wonUHV(Civ.MOSCOW, 2)
        elif (
            gc.getMap().plot(*CIV_CAPITAL_LOCATIONS[Civ.BYZANTIUM]).getPlotCity().getOwner()
            == Civ.MOSCOW
        ):
            wonUHV(Civ.MOSCOW, 2)


def checkSweden(iGameTurn):

    # Old UHVs: Conquer Gotaland, Svealand, Norrland, Skaneland, Gotland and Osterland in 1600
    # 			Don't lose any cities to Poland, Lithuania or Russia before 1700
    # 			Have 15 cities in Saxony, Brandenburg, Holstein, Pomerania, Prussia, Greater Poland, Masovia, Suvalkija, Lithuania, Livonia, Estonia, Smolensk, Polotsk, Minsk, Murom, Chernigov, Moscow, Novgorod and Rostov in 1750

    # UHV 1: Have six cities in Norrland, Osterland and Karelia in 1323
    if iGameTurn == year(1323):
        if isPossibleUHV(Civ.SWEDEN, 0, True):
            iNumCities = 0
            for iProv in tSwedenControl:
                iNumCities += player(Civ.SWEDEN).getProvinceCityCount(iProv)
            if iNumCities >= 6:
                wonUHV(Civ.SWEDEN, 0)
            else:
                lostUHV(Civ.SWEDEN, 0)

    # UHV 2: Raze 5 Catholic cities while being Protestant by 1660
    # Controlled in the onCityRazed function
    elif iGameTurn == year(1660):
        expireUHV(Civ.SWEDEN, 1)

    # UHV 3: Control every coastal city on the Baltic Sea in 1750
    elif iGameTurn == year(1750):
        if isPossibleUHV(Civ.SWEDEN, 2, True):
            if UniquePowers.getNumForeignCitiesOnBaltic(Civ.SWEDEN, True) > 0:
                lostUHV(Civ.SWEDEN, 2)
            else:
                wonUHV(Civ.SWEDEN, 2)


def checkDutch(iGameTurn):

    # UHV 1: Settle 5 Great Merchants in Amsterdam by 1750
    if isPossibleUHV(Civ.DUTCH, 0, True):
        pPlot = gc.getMap().plot(*CIV_CAPITAL_LOCATIONS[Civ.DUTCH])
        if pPlot.isCity():
            city = pPlot.getPlotCity()
            if (
                city.getFreeSpecialistCount(Specialist.GREAT_MERCHANT) >= 5
                and city.getOwner() == Civ.DUTCH
            ):
                wonUHV(Civ.DUTCH, 0)
    if iGameTurn == year(1750):
        expireUHV(Civ.DUTCH, 0)

    # UHV 2: Build 3 Colonies and complete both Trading Companies
    # Controlled in the onProjectBuilt function

    # UHV 3: Become the richest country in Europe
    if isPossibleUHV(Civ.DUTCH, 2, True):
        iGold = player(Civ.DUTCH).getGold()
        bMost = True
        for iCiv in civilizations().majors().ids():
            if iCiv == Civ.DUTCH:
                continue
            pPlayer = gc.getPlayer(iCiv)
            if pPlayer.isAlive():
                if pPlayer.getGold() > iGold:
                    bMost = False
                    break
        if bMost:
            wonUHV(Civ.DUTCH, 2)


def checkProvincesStates(iPlayer, tProvinces):
    pPlayer = gc.getPlayer(iPlayer)
    for iProv in tProvinces:
        if pPlayer.getProvinceCurrentState(iProv) < ProvinceStatus.CONQUER:
            return False
    return True


def wonUHV(iCiv, iUHV):
    info("game", "UHV%d won: %s", (iUHV + 1, civ_name(iCiv)))  # HHG
    pCiv = gc.getPlayer(iCiv)
    pCiv.setUHV(iUHV, 1)
    pCiv.changeStabilityBase(StabilityCategory.EXPANSION, 3)
    if human() == iCiv:
        if iUHV == 0:
            sText = text("TXT_KEY_UHV_ORDINAL_1")  # HHG: was "first"
        elif iUHV == 1:
            sText = text("TXT_KEY_UHV_ORDINAL_2")  # HHG: was "second"
        elif iUHV == 2:
            sText = text("TXT_KEY_UHV_ORDINAL_3")  # HHG: was "third"
        show(text("TXT_KEY_VICTORY_UHV_GOAL_WON", sText))


def lostUHV(iCiv, iUHV):
    info("game", "UHV%d lost: %s", (iUHV + 1, civ_name(iCiv)))  # HHG
    pCiv = gc.getPlayer(iCiv)
    pCiv.setUHV(iUHV, 0)
    if human() == iCiv:
        if iUHV == 0:
            sText = text("TXT_KEY_UHV_ORDINAL_1")  # HHG: was "first"
        elif iUHV == 1:
            sText = text("TXT_KEY_UHV_ORDINAL_2")  # HHG: was "second"
        elif iUHV == 2:
            sText = text("TXT_KEY_UHV_ORDINAL_3")  # HHG: was "third"
        show(text("TXT_KEY_VICTORY_UHV_GOAL_LOST", sText))


def switchUHV(iNewCiv, iOldCiv):
    pPlayer = gc.getPlayer(iNewCiv)
    for i in range(3):
        pPlayer.setUHV(i, -1)
    if data.ignore_ai_uhv:
        setAllUHVFailed(iOldCiv)


def isPossibleUHV(iCiv, iUHV, bAlreadyAIChecked):
    pCiv = gc.getPlayer(iCiv)
    if pCiv.getUHV(iUHV) != -1:
        return False
    if not pCiv.isAlive():
        return False

    if not bAlreadyAIChecked:
        if (
            iCiv != human() and data.ignore_ai_uhv
        ):  # Skip calculations if no AI UHV option is enabled
            return False

    return True


def expireUHV(iCiv, iUHV):
    # UHVs have to expire on the given deadline, even if the civ is not alive currently (would be an issue on respawns otherwise)
    # if isPossibleUHV(iCiv, iUHV, True):
    pCiv = gc.getPlayer(iCiv)
    if pCiv.getUHV(iUHV) == -1:
        lostUHV(iCiv, iUHV)


def set1200UHVDone(iCiv):
    # HHG: Byzantium and France have own 1200AD UHV1s (Palaiologan Renaissance, Hundred Years' War), no longer preset
    if iCiv == Civ.BYZANTIUM:
        pass
    # HHG: France has an own 1200AD UHV1 (The Hundred Years' War), no longer preset as won
    # HHG: Arabia has an own 1200AD UHV1 (The Jihad), no longer preset as won
    # HHG: Bulgaria has an own 1200AD UHV1 (Lord of Thrace, by 1304), no longer preset as won
    # HHG: Venice has an own 1200AD UHV1 (The Return to Dalmatia, by 1420) and UHV2, no longer preset; the old comment
    # promised conquerors near Constantinople, which the 1200AD setup never created
    # HHG: Germany has an own 1200AD UHV1 (The Imperial Diet, by 1495), no longer preset as won
    # HHG: Norway has own 1200AD goals for UHV1 (The Old Covenant) and UHV2 (The Double Kingdom), no longer preset
    # HHG: Denmark has an own 1200AD UHV1 (The Treaty of Ribe, in 1460), no longer preset as won
    elif iCiv == Civ.SCOTLAND:
        player(Civ.SCOTLAND).setUHVCounter(1, 600)  # HHG: was 100; 600 = the 500AD pace (7.5 per turn) for the 120 turns left
    elif iCiv == Civ.KIEV:  # HHG: UHV3 food counter - the food of 882-1200 as a base, 3000 left to produce by 1300
        player(Civ.KIEV).setUHVCounter(2, 22000)
    elif iCiv == Civ.POLAND:  # HHG: UHV3 counter - the Jewish Quarter of Krakow in the 1200AD map (scenario buildings are not counted)
        player(Civ.POLAND).setUHVCounter(2, 1)


# HHG - start: deadline year of every goal (the year its check decides it; None = no deadline), for the Victory screen's
# "turns left"; taken from the check functions below - keep both in step
UHV_DEADLINES = {
    Civ.BYZANTIUM: (632, 1282, 1453),
    Civ.FRANCE: (840, 1291, None),
    Civ.ARABIA: (850, 1291, None),
    Civ.BULGARIA: (917, 1259, 1396),
    Civ.CORDOBA: (961, 1309, 1492),
    Civ.VENECIA: (1004, 1204, None),
    Civ.BURGUNDY: (1336, 1376, 1473),
    Civ.GERMANY: (1167, None, 1648),
    Civ.NOVGOROD: (1284, 1397, 1478),
    Civ.NORWAY: (1066, 1194, 1320),
    Civ.KIEV: (1250, 1288, 1300),
    Civ.HUNGARY: (1490, 1541, None),
    Civ.CASTILE: (1492, 1588, 1648),
    Civ.DENMARK: (1050, 1523, None),
    Civ.SCOTLAND: (1296, 1560, 1700),
    Civ.POLAND: (1520, 1569, None),
    Civ.GENOA: (1400, 1566, 1625),
    Civ.MOROCCO: (1248, 1465, 1578),
    Civ.ENGLAND: (1452, None, None),
    Civ.PORTUGAL: (None, 1640, None),
    Civ.ARAGON: (1282, 1444, 1474),
    Civ.SWEDEN: (1323, 1660, 1750),
    Civ.PRUSSIA: (1410, 1763, None),
    Civ.LITHUANIA: (1386, 1430, 1795),
    Civ.AUSTRIA: (1617, 1700, 1780),
    Civ.OTTOMAN: (1517, 1616, 1683),
    Civ.MOSCOW: (1482, None, None),
    Civ.DUTCH: (1750, None, None),
}


# goals of a 1200AD start that differ from the 500AD ones: own deadlines and an own text key (<key>_1200AD)
UHV_DEADLINES_1200AD = {
    Civ.VENECIA: (1420, 1261, None),
    Civ.KIEV: (None, 1362, 1300),
    Civ.FRANCE: (1453, 1291, None),
    Civ.BYZANTIUM: (1347, 1282, 1453),
    Civ.ARABIA: (1365, 1291, None),
    Civ.BULGARIA: (1304, 1350, 1396),
    Civ.GERMANY: (1495, None, 1648),
    Civ.DENMARK: (1460, 1523, None),
    Civ.NORWAY: (1262, None, 1320),
}


def getUHVTextKey(iPlayer, iUHV):
    # the goal text key; the DLL already picks the _1200AD variant of a 1200AD start where one exists
    return player(iPlayer).getUHVDescription(iUHV).encode("ascii", "replace")


def getUHVText(iPlayer, iUHV):
    # HHG: the goal text with the province lists of its regions filled in (DLL, Provinces/CIV4RegionInfos.xml)
    return player(iPlayer).getUHVText(iUHV)


def getUHVTurnsLeft(iPlayer, iUHV):
    tDeadlines = UHV_DEADLINES.get(iPlayer)
    if get_scenario() == Scenario.i1200AD and UHV_DEADLINES_1200AD.has_key(iPlayer):
        tDeadlines = UHV_DEADLINES_1200AD[iPlayer]
    if not tDeadlines or tDeadlines[iUHV] is None:
        return -1
    return max(0, year(tDeadlines[iUHV]) - turn())


# goal provinces shown on the map from the Victory screen: green held, red missing; cleared at the human's next turn
bGoalOverlay = False


def showGoalOverlay(lProvinces, lPlots):
    # lProvinces: [(iProvince, colour type)], lPlots: [(x, y, colour type)]; only plots the human has seen
    global bGoalOverlay
    engine = CyEngine()
    engine.clearColoredPlots(PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_WORLD_BUILDER)
    dColor = {}
    for iProv, szColor in lProvinces:
        dColor[iProv] = szColor
    iTeam = gc.getPlayer(human()).getTeam()
    bDebug = gc.getGame().isDebugMode()
    map = CyMap()
    if dColor:
        for i in range(map.numPlots()):
            pPlot = map.plotByIndex(i)
            iProv = pPlot.getProvinceID()  # HHG: getProvince() reads the unused old member
            if dColor.has_key(iProv) and (bDebug or pPlot.isRevealed(iTeam, False)):
                engine.addColoredPlotAlt(
                    pPlot.getX(),
                    pPlot.getY(),
                    int(PlotStyles.PLOT_STYLE_BOX_FILL),
                    int(PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_WORLD_BUILDER),
                    dColor[iProv],
                    0.3,
                )
    for x, y, szColor in lPlots:
        engine.addColoredPlotAlt(
            x,
            y,
            int(PlotStyles.PLOT_STYLE_CIRCLE),
            int(PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_WORLD_BUILDER),
            szColor,
            0.8,
        )
    bGoalOverlay = True


def clearGoalProvinces():
    global bGoalOverlay
    if bGoalOverlay:
        CyEngine().clearColoredPlots(PlotLandscapeLayers.PLOT_LANDSCAPE_LAYER_WORLD_BUILDER)
        bGoalOverlay = False


@handler("BeginPlayerTurn")
def clearGoalOverlay(iGameTurn, iPlayer):
    if iPlayer == human():
        clearGoalProvinces()


# HHG - end


@handler("BeginPlayerTurn")
def checkPlayerTurn(iGameTurn, iPlayer):
    switchConditionsPerCiv = {
        Civ.BYZANTIUM: checkByzantium,
        Civ.FRANCE: checkFrankia,
        Civ.ARABIA: checkArabia,
        Civ.BULGARIA: checkBulgaria,
        Civ.CORDOBA: checkCordoba,
        Civ.VENECIA: checkVenecia,
        Civ.BURGUNDY: checkBurgundy,
        Civ.GERMANY: checkGermany,
        Civ.NOVGOROD: checkNovgorod,
        Civ.NORWAY: checkNorway,
        Civ.KIEV: checkKiev,
        Civ.HUNGARY: checkHungary,
        Civ.CASTILE: checkSpain,
        Civ.DENMARK: checkDenmark,
        Civ.SCOTLAND: checkScotland,
        Civ.POLAND: checkPoland,
        Civ.GENOA: checkGenoa,
        Civ.MOROCCO: checkMorocco,
        Civ.ENGLAND: checkEngland,
        Civ.PORTUGAL: checkPortugal,
        Civ.ARAGON: checkAragon,
        Civ.SWEDEN: checkSweden,
        Civ.PRUSSIA: checkPrussia,
        Civ.LITHUANIA: checkLithuania,
        Civ.AUSTRIA: checkAustria,
        Civ.OTTOMAN: checkTurkey,
        Civ.MOSCOW: checkMoscow,
        Civ.DUTCH: checkDutch,
    }

    pPlayer = gc.getPlayer(iPlayer)
    if iPlayer != human() and data.ignore_ai_uhv:
        return
    if not gc.getGame().isVictoryValid(7):  # 7 == historical
        return
    if not pPlayer.isAlive():
        return
    if iPlayer not in switchConditionsPerCiv:  # HHG: was iPlayer >= civilizations().main().len() - the playable count
        return  # (26 in 1200 AD: Cordoba/Burgundy not playable) cut off Moscow and the Dutch

    switchConditionsPerCiv[iPlayer](iGameTurn)

    # Generic checks:
    if not pPlayer.getUHV2of3():
        if (
            countAchievedGoals(iPlayer) >= 2
        ):  # in case the last 2 goals were achieved in the same turn
            # intermediate bonus
            pPlayer.setUHV2of3(True)
            if pPlayer.getNumCities() > 0:  # this check is needed, otherwise game crashes
                capital = pPlayer.getCapitalCity()
                # 3Miro: Golden Age after 2/3 victories
                capital.setHasRealBuilding(Building.TRIUMPHAL_ARCH, True)
                if pPlayer.isHuman():
                    message(
                        iPlayer, text("TXT_KEY_VICTORY_INTERMEDIATE"), color=MessageData.PURPLE
                    )
                    for iCiv in civilizations().majors().ids():
                        if iCiv != iPlayer:
                            pCiv = gc.getPlayer(iCiv)
                            if pCiv.isAlive():
                                iAttitude = pCiv.AI_getAttitude(iPlayer)
                                if iAttitude != 0:
                                    # HHG: was AI_setAttitudeExtra(iPlayer, iAttitude - 1): set the extra points to the
                                    # attitude level - 1 (Friendly +3 ...), wiped other modifiers; now one point less
                                    pCiv.AI_changeAttitudeExtra(iPlayer, -1)

                    # Absinthe: maximum 3 of your rivals declare war on you
                    lCivs = [
                        iCiv
                        for iCiv in civilizations().majors().filter(lambda c: c.id != Civ.POPE).ids()  # HHG: was main() (playable civs only)
                        if iCiv != iPlayer and gc.getPlayer(iCiv).isAlive()
                    ]
                    iWarCounter = 0
                    # we run through a randomized list of all available civs
                    shuffle(lCivs)  # HHG: synced random, was random.shuffle
                    for iCiv in lCivs:
                        pCiv = gc.getPlayer(iCiv)
                        teamCiv = gc.getTeam(pCiv.getTeam())
                        # skip civ if it's vassal (safety check for own vassals, want to look for the master for other vassals)
                        if teamCiv.isAVassal():
                            continue
                        if teamCiv.canDeclareWar(pPlayer.getTeam()):
                            if pCiv.canContact(iPlayer) and not teamCiv.isAtWar(iPlayer):
                                iModifier = 0
                                # bigger chance for civs which hate you
                                if pCiv.AI_getAttitude(iPlayer) == 0:
                                    iModifier += 3
                                elif pCiv.AI_getAttitude(iPlayer) == 1:
                                    iModifier += 1
                                elif pCiv.AI_getAttitude(iPlayer) == 3:
                                    iModifier -= 1
                                elif pCiv.AI_getAttitude(iPlayer) == 4:
                                    iModifier -= 3
                                # bigger chance for close civs
                                PlayerCapital = gc.getPlayer(iPlayer).getCapitalCity()
                                CivCapital = gc.getPlayer(iCiv).getCapitalCity()
                                iDistance = calculateDistance(
                                    CivCapital.getX(),
                                    CivCapital.getY(),
                                    PlayerCapital.getX(),
                                    PlayerCapital.getY(),
                                )
                                if iDistance < 20:
                                    iModifier += 2
                                elif iDistance < 40:
                                    iModifier += 1
                                # bigger chance for big civs
                                if pCiv.getNumCities() > 19:
                                    iModifier += 4
                                elif pCiv.getNumCities() > 14:
                                    iModifier += 3
                                elif pCiv.getNumCities() > 9:
                                    iModifier += 2
                                elif pCiv.getNumCities() > 4:
                                    iModifier += 1
                                iRndnum = rand(7)
                                if iRndnum + iModifier > 6:
                                    teamCiv.declareWar(pPlayer.getTeam(), True, -1)
                                    iWarCounter += 1
                                    if iWarCounter == 3:
                                        break
                    if iWarCounter > 0:
                        message(
                            iPlayer,
                            text("TXT_KEY_VICTORY_RIVAL_CIVS"),
                            color=MessageData.LIGHT_RED,
                        )

    if gc.getGame().getWinner() == -1:
        if pPlayer.getUHV(0) == 1 and pPlayer.getUHV(1) == 1 and pPlayer.getUHV(2) == 1:
            info("game", "historical victory: %s", civ_name(iPlayer))  # HHG
            gc.getGame().setWinner(iPlayer, 7)  # Historical Victory
