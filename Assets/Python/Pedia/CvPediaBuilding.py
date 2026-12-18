## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
##
## Sevopedia
##   sevotastic.blogspot.com
##   sevotastic@yahoo.com
##


from CvPythonExtensions import *
from Core import text
from CoreTypes import PlagueType
import CvUtil
import CvScreenEnums

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class CvPediaBuilding:
    "Civilopedia Screen for Buildings"

    def __init__(self, main):
        self.iBuilding = -1
        self.bLastBuildingType = False
        self.top = main

        self.BUTTON_SIZE = 46

        # HHG - start: common page layout (picture + key facts / effects / requires / Civilopedia text), every block as
        # wide as the page; was a 323 wide top and requires block with the model beside them and the effects below
        X0 = self.top.X_PEDIA_PAGE + 20
        R = self.top.W_SCREEN - 24
        GAP = 5

        self.X_BUILDING_PANE = X0
        self.Y_BUILDING_PANE = self.top.Y_PEDIA_PAGE + 4
        self.W_BUILDING_PANE = R - X0
        self.H_BUILDING_PANE = 116

        self.W_BUILDING_ANIMATION = 180
        self.X_BUILDING_ANIMATION = R - self.W_BUILDING_ANIMATION - 5
        self.Y_BUILDING_ANIMATION = self.Y_BUILDING_PANE + 3
        self.H_BUILDING_ANIMATION = 110
        self.X_ROTATION_BUILDING_ANIMATION = -20
        self.Z_ROTATION_BUILDING_ANIMATION = 30
        self.SCALE_ANIMATION = 0.7

        self.X_STATS_PANE = self.X_BUILDING_PANE + 110
        self.Y_STATS_PANE = self.Y_BUILDING_PANE + 8
        self.W_STATS_PANE = self.X_BUILDING_ANIMATION - 10 - self.X_STATS_PANE
        self.H_STATS_PANE = self.H_BUILDING_PANE - 16

        self.X_ICON = self.X_BUILDING_PANE + 8
        self.Y_ICON = self.Y_BUILDING_PANE + 8
        self.W_ICON = 100
        self.H_ICON = 100
        self.ICON_SIZE = 64

        self.X_SPECIAL_PANE = X0
        self.Y_SPECIAL_PANE = self.Y_BUILDING_PANE + self.H_BUILDING_PANE + GAP
        self.W_SPECIAL_PANE = R - X0
        self.H_SPECIAL_PANE = 160

        # HHG: requires left | allows right (half width each)
        HALF = (R - X0 - GAP) / 2
        self.X_PREREQ_PANE = X0
        self.Y_PREREQ_PANE = self.Y_SPECIAL_PANE + self.H_SPECIAL_PANE + GAP
        self.W_PREREQ_PANE = HALF
        self.H_PREREQ_PANE = 110

        self.X_ALLOWS_PANE = X0 + HALF + GAP
        self.Y_ALLOWS_PANE = self.Y_PREREQ_PANE
        self.W_ALLOWS_PANE = R - self.X_ALLOWS_PANE
        self.H_ALLOWS_PANE = self.H_PREREQ_PANE

        self.X_HISTORY_PANE = X0
        self.Y_HISTORY_PANE = self.Y_PREREQ_PANE + self.H_PREREQ_PANE + GAP
        self.W_HISTORY_PANE = R - X0
        self.H_HISTORY_PANE = 700 - self.Y_HISTORY_PANE
        # HHG - end

    # Screen construction function
    def interfaceScreen(self, iBuilding):

        self.iBuilding = iBuilding

        self.top.deleteAllWidgets()

        screen = self.top.getScreen()

        bNotActive = not screen.isActive()
        if bNotActive:
            self.top.setPediaCommonWidgets()

        # Header...
        szHeader = (
            u"<font=4b>" + gc.getBuildingInfo(self.iBuilding).getDescription().upper() + u"</font>"
        )
        szHeaderId = self.top.getNextWidgetName()
        screen.setLabel(
            szHeaderId,
            "Background",
            szHeader,
            CvUtil.FONT_CENTER_JUSTIFY,
            self.top.X_SCREEN,
            self.top.Y_TITLE,
            0,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_GENERAL,
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_BUILDING,
            iBuilding,
        )

        # Top
        iType = self.getBuildingType(iBuilding)
        if iType == 2:
            link = CivilopediaPageTypes.CIVILOPEDIA_PAGE_WONDER
        elif iType == 1:
            link = 19  # HHG: the national projects category (CvPediaMain.CATEGORY_NATIONAL)
        else:
            link = CivilopediaPageTypes.CIVILOPEDIA_PAGE_BUILDING
        screen.setText(
            self.top.getNextWidgetName(),
            "Background",
            self.top.MENU_TEXT,
            CvUtil.FONT_LEFT_JUSTIFY,
            self.top.X_MENU,
            self.top.Y_MENU,
            0,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_PEDIA_MAIN,
            link,
            -1,
        )

        screen.setText(
            self.top.getNextWidgetName(),
            "Background",
            self.top.MENU_TEXT,
            CvUtil.FONT_LEFT_JUSTIFY,
            self.top.X_MENU,
            self.top.Y_MENU,
            0,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_PEDIA_MAIN,
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_BUILDING,
            -1,
        )

        if self.top.iLastScreen != CvScreenEnums.PEDIA_BUILDING or bNotActive:
            if self.top.iLastScreen != CvScreenEnums.PEDIA_MAIN:
                self.placeLinks()
            self.top.iLastScreen = CvScreenEnums.PEDIA_BUILDING

        screen.addPanel(
            self.top.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_BUILDING_PANE,
            self.Y_BUILDING_PANE,
            self.W_BUILDING_PANE,
            self.H_BUILDING_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        # Icon
        screen.addPanel(
            self.top.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_ICON,
            self.Y_ICON,
            self.W_ICON,
            self.H_ICON,
            PanelStyles.PANEL_STYLE_MAIN,
        )
        screen.addDDSGFC(
            self.top.getNextWidgetName(),
            gc.getBuildingInfo(self.iBuilding).getButton(),
            self.X_ICON + self.W_ICON / 2 - self.ICON_SIZE / 2,
            self.Y_ICON + self.H_ICON / 2 - self.ICON_SIZE / 2,
            self.ICON_SIZE,
            self.ICON_SIZE,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        # Building animation
        screen.addBuildingGraphicGFC(
            self.top.getNextWidgetName(),
            self.iBuilding,
            self.X_BUILDING_ANIMATION,
            self.Y_BUILDING_ANIMATION,
            self.W_BUILDING_ANIMATION,
            self.H_BUILDING_ANIMATION,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            self.X_ROTATION_BUILDING_ANIMATION,
            self.Z_ROTATION_BUILDING_ANIMATION,
            self.SCALE_ANIMATION,
            True,
        )

        self.placeStats()

        self.placeRequires()

        self.placeAllows()

        self.placeSpecial()

        self.placeHistory()

    # Place happiness/health/commerce/great people modifiers
    def placeStats(self):

        screen = self.top.getScreen()

        buildingInfo = gc.getBuildingInfo(self.iBuilding)

        panelName = self.top.getNextWidgetName()

        screen.addListBoxGFC(
            panelName,
            "",
            self.X_STATS_PANE,
            self.Y_STATS_PANE,
            self.W_STATS_PANE,
            self.H_STATS_PANE,
            TableStyles.TABLE_STYLE_EMPTY,
        )
        screen.enableSelect(panelName, False)

        if isWorldWonderClass(gc.getBuildingInfo(self.iBuilding).getBuildingClassType()):
            iMaxInstances = gc.getBuildingClassInfo(
                gc.getBuildingInfo(self.iBuilding).getBuildingClassType()
            ).getMaxGlobalInstances()
            szBuildingType = text("TXT_KEY_PEDIA_WORLD_WONDER")
            if iMaxInstances > 1:
                szBuildingType += " " + text("TXT_KEY_PEDIA_WONDER_INSTANCES", iMaxInstances)
            # HHG: the line also for a single instance (was drawn only inside the "if")
            screen.appendListBoxStringNoUpdate(
                panelName,
                u"<font=4>" + szBuildingType.upper() + u"</font>",
                WidgetTypes.WIDGET_GENERAL,
                0,
                0,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        if isTeamWonderClass(gc.getBuildingInfo(self.iBuilding).getBuildingClassType()):
            iMaxInstances = gc.getBuildingClassInfo(
                gc.getBuildingInfo(self.iBuilding).getBuildingClassType()
            ).getMaxTeamInstances()
            szBuildingType = text("TXT_KEY_PEDIA_NATIONAL_BUILDING")
            if iMaxInstances > 1:
                szBuildingType += " " + text("TXT_KEY_PEDIA_WONDER_INSTANCES", iMaxInstances)
            # HHG: the line also for a single instance (was drawn only inside the "if")
            screen.appendListBoxStringNoUpdate(
                panelName,
                u"<font=3>" + szBuildingType.upper() + u"</font>",
                WidgetTypes.WIDGET_GENERAL,
                0,
                0,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        if isNationalWonderClass(gc.getBuildingInfo(self.iBuilding).getBuildingClassType()):
            iMaxInstances = gc.getBuildingClassInfo(
                gc.getBuildingInfo(self.iBuilding).getBuildingClassType()
            ).getMaxPlayerInstances()
            szBuildingType = text("TXT_KEY_PEDIA_NATIONAL_BUILDING")
            if iMaxInstances > 1:
                szBuildingType += " " + text("TXT_KEY_PEDIA_WONDER_INSTANCES", iMaxInstances)
            # HHG: the line also for a single instance (was drawn only inside the "if")
            screen.appendListBoxStringNoUpdate(
                panelName,
                u"<font=3>" + szBuildingType.upper() + u"</font>",
                WidgetTypes.WIDGET_GENERAL,
                0,
                0,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        if buildingInfo.getProductionCost() > 0:
            if self.top.iActivePlayer == -1:
                szCost = text(
                    "TXT_KEY_PEDIA_COST",
                    (
                        buildingInfo.getProductionCost()
                        * gc.getDefineINT("BUILDING_PRODUCTION_PERCENT")
                    )
                    / 100,
                )
            else:
                szCost = text(
                    "TXT_KEY_PEDIA_COST",
                    gc.getPlayer(self.top.iActivePlayer).getBuildingProductionNeeded(
                        self.iBuilding
                    ),
                )
            screen.appendListBoxStringNoUpdate(
                panelName,
                u"<font=3>"
                + szCost.upper()
                + u"%c" % gc.getYieldInfo(YieldTypes.YIELD_PRODUCTION).getChar()
                + u"</font>",
                WidgetTypes.WIDGET_GENERAL,
                0,
                0,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        # HHG - start: value and icon only (the German words overflowed the box), grouped on few lines:
        # yields and commerce on one line, happiness/health/Great People on another, at most 3 values per line
        lValues = []
        for k in range(YieldTypes.NUM_YIELD_TYPES):
            iValue = buildingInfo.getYieldChange(k)
            if iValue != 0:
                lValues.append(u"%+d%c" % (iValue, gc.getYieldInfo(k).getChar()))
        for k in range(CommerceTypes.NUM_COMMERCE_TYPES):
            iValue = buildingInfo.getObsoleteSafeCommerceChange(k) + buildingInfo.getCommerceChange(k)
            if iValue != 0:
                lValues.append(u"%+d%c" % (iValue, gc.getCommerceInfo(k).getChar()))
        self.appendValueLines(screen, panelName, lValues)

        iHappiness = buildingInfo.getHappiness()
        iHealth = buildingInfo.getHealth()
        if self.top.iActivePlayer != -1:
            if self.iBuilding == gc.getCivilizationInfo(
                gc.getPlayer(self.top.iActivePlayer).getCivilizationType()
            ).getCivilizationBuildings(buildingInfo.getBuildingClassType()):
                iHappiness += gc.getPlayer(self.top.iActivePlayer).getExtraBuildingHappiness(
                    self.iBuilding
                )
                iHealth += gc.getPlayer(self.top.iActivePlayer).getExtraBuildingHealth(
                    self.iBuilding
                )
        lValues = []
        if iHappiness > 0:
            lValues.append(u"+%d%c" % (iHappiness, CyGame().getSymbolID(FontSymbols.HAPPY_CHAR)))
        elif iHappiness < 0:
            lValues.append(u"+%d%c" % (-iHappiness, CyGame().getSymbolID(FontSymbols.UNHAPPY_CHAR)))
        if iHealth > 0:
            lValues.append(u"+%d%c" % (iHealth, CyGame().getSymbolID(FontSymbols.HEALTHY_CHAR)))
        elif iHealth < 0:
            lValues.append(u"+%d%c" % (-iHealth, CyGame().getSymbolID(FontSymbols.UNHEALTHY_CHAR)))
        if buildingInfo.getGreatPeopleRateChange() != 0:
            lValues.append(
                u"%+d%c" % (buildingInfo.getGreatPeopleRateChange(), CyGame().getSymbolID(FontSymbols.GREAT_PEOPLE_CHAR))
            )
        self.appendValueLines(screen, panelName, lValues)
        # HHG - end

        screen.updateListBox(panelName)

    # HHG - start: list box lines of "+N[icon]" values, at most 3 per line
    def appendValueLines(self, screen, panelName, lValues):
        for i in range(0, len(lValues), 3):
            screen.appendListBoxStringNoUpdate(
                panelName,
                u"<font=3>" + u"  ".join(lValues[i:i + 3]) + u"</font>",
                WidgetTypes.WIDGET_GENERAL,
                0,
                0,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

    # HHG - end

    # Place prereqs (techs, resources)
    def placeRequires(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_REQUIRES"),
            "",
            False,
            True,
            self.X_PREREQ_PANE,
            self.Y_PREREQ_PANE,
            self.W_PREREQ_PANE,
            self.H_PREREQ_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        screen.attachLabel(panelName, "", "  ")

        # add tech buttons
        # HHG (user 2026-12-12): not for a shrine - RFCE places it in the holy city when the religion is founded, its tech
        # is never checked (only the religion counts)
        bShrine = gc.getBuildingInfo(self.iBuilding).getHolyCity() >= 0 and gc.getBuildingInfo(self.iBuilding).getProductionCost() < 0
        for iPrereq in range(gc.getNumTechInfos()):
            if not bShrine and isTechRequiredForBuilding(iPrereq, self.iBuilding):
                self.top.attachRequirement(panelName, gc.getTechInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iPrereq, 1)

        # add resource buttons
        iPrereq = gc.getBuildingInfo(self.iBuilding).getPrereqAndBonus()
        if iPrereq >= 0:
            self.top.attachRequirement(panelName, gc.getBonusInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, iPrereq, -1)

        for k in range(gc.getNUM_BUILDING_PREREQ_OR_BONUSES()):
            iPrereq = gc.getBuildingInfo(self.iBuilding).getPrereqOrBonuses(k)
            if iPrereq >= 0:
                self.top.attachRequirement(panelName, gc.getBonusInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, iPrereq, -1)

        iCorporation = gc.getBuildingInfo(self.iBuilding).getFoundsCorporation()
        bFirst = True
        if iCorporation >= 0:
            for k in range(gc.getNUM_CORPORATION_PREREQ_BONUSES()):
                iPrereq = gc.getCorporationInfo(iCorporation).getPrereqBonus(k)
                if iPrereq >= 0:
                    if not bFirst:
                        screen.attachLabel(panelName, "", text("TXT_KEY_OR"))
                    else:
                        bFirst = False
                    self.top.attachRequirement(panelName, gc.getBonusInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, iPrereq, -1)

        # HHG - start: buildings this one needs in the city (or in the empire)
        info = gc.getBuildingInfo(self.iBuilding)
        for iClass in range(gc.getNumBuildingClassInfos()):
            if info.isBuildingClassNeededInCity(iClass) or info.getPrereqNumOfBuildingClass(iClass) > 0:
                iPrereq = self.getCivBuilding(iClass)
                if iPrereq >= 0:
                    self.top.attachRequirement(panelName, gc.getBuildingInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING, iPrereq, -1)
        # HHG - end

        # add religion button
        iPrereq = gc.getBuildingInfo(self.iBuilding).getPrereqReligion()
        if iPrereq >= 0:
            self.top.attachRequirement(panelName, gc.getReligionInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION, iPrereq, -1)

        # add company buttons
        iPrereq = gc.getBuildingInfo(self.iBuilding).getPrereqCorporation()
        if iPrereq >= 0:
            self.top.attachRequirement(panelName, gc.getCorporationInfo(iPrereq).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CORPORATION, iPrereq, -1)

    # HHG - start: the building of a class for the active civilization (its unique one), else the default building
    def getCivBuilding(self, iClass):
        if self.top.iActivePlayer != -1:
            iCiv = gc.getPlayer(self.top.iActivePlayer).getCivilizationType()
            return gc.getCivilizationInfo(iCiv).getCivilizationBuildings(iClass)  # -1: the civ cannot build it
        return gc.getBuildingClassInfo(iClass).getDefaultBuildingIndex()

    def getCivUnit(self, iUnitClass):
        if self.top.iActivePlayer != -1:
            iCiv = gc.getPlayer(self.top.iActivePlayer).getCivilizationType()
            return gc.getCivilizationInfo(iCiv).getCivilizationUnits(iUnitClass)  # -1: the civ cannot train it
        return gc.getUnitClassInfo(iUnitClass).getDefaultUnitIndex()

    # units and buildings that need this building
    def placeAllows(self):
        screen = self.top.getScreen()
        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_ALLOWS"),
            "",
            False,
            True,
            self.X_ALLOWS_PANE,
            self.Y_ALLOWS_PANE,
            self.W_ALLOWS_PANE,
            self.H_ALLOWS_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachLabel(panelName, "", "  ")

        iClass = gc.getBuildingInfo(self.iBuilding).getBuildingClassType()
        for iUnitClass in range(gc.getNumUnitClassInfos()):
            iUnit = self.getCivUnit(iUnitClass)
            if iUnit < 0:
                continue
            iPrereq = gc.getUnitInfo(iUnit).getPrereqBuilding()
            if iPrereq >= 0 and gc.getBuildingInfo(iPrereq).getBuildingClassType() == iClass:
                screen.attachImageButton(
                    panelName,
                    "",
                    gc.getUnitInfo(iUnit).getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT,
                    iUnit,
                    1,
                    False,
                )
        for iLoopClass in range(gc.getNumBuildingClassInfos()):
            iBuilding = self.getCivBuilding(iLoopClass)
            if iBuilding < 0 or iBuilding == self.iBuilding:
                continue
            info = gc.getBuildingInfo(iBuilding)
            if info.isBuildingClassNeededInCity(iClass) or info.getPrereqNumOfBuildingClass(iClass) > 0:
                screen.attachImageButton(
                    panelName,
                    "",
                    info.getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING,
                    iBuilding,
                    -1,
                    False,
                )

    # HHG - end

    # Place Special abilities
    def placeSpecial(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_SPECIAL_ABILITIES"),
            "",
            True,
            False,
            self.X_SPECIAL_PANE,
            self.Y_SPECIAL_PANE,
            self.W_SPECIAL_PANE,
            self.H_SPECIAL_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        listName = self.top.getNextWidgetName()

        szSpecialText = CyGameTextMgr().getBuildingHelp(self.iBuilding, True, False, False, None)[
            1:
        ]

        screen.addMultilineText(
            listName,
            szSpecialText,
            self.X_SPECIAL_PANE + 5,
            self.Y_SPECIAL_PANE + 27,  # HHG: was + 30 / - 35: 6 px more text height (a full block got a 2-3 px scroll bar)
            self.W_SPECIAL_PANE - 10,
            self.H_SPECIAL_PANE - 29,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

    def placeHistory(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_CIVILOPEDIA_HISTORY"),
            "",
            True,
            True,
            self.X_HISTORY_PANE,
            self.Y_HISTORY_PANE,
            self.W_HISTORY_PANE,
            self.H_HISTORY_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        textName = self.top.getNextWidgetName()
        #         screen.attachMultilineText( panelName, textName, gc.getBuildingInfo(self.iBuilding).getCivilopedia(),WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
        screen.addMultilineText(
            textName,
            gc.getBuildingInfo(self.iBuilding).getCivilopedia(),
            self.X_HISTORY_PANE + 15,
            self.Y_HISTORY_PANE + 40,
            self.W_HISTORY_PANE - (15 * 2),
            self.H_HISTORY_PANE - (15 * 2) - 25,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

    def placeLinks(self):

        screen = self.top.getScreen()

        self.top.placeLinks()

        iType = self.getBuildingType(self.iBuilding)
        if iType == 2:
            self.top.placeWonders()
        elif iType == 1:
            self.top.placeNationalProjects()
        else:
            self.top.placeBuildings()

    def getBuildingType(self, iBuilding):
        # HHG (user 2026-12-12): 2 world wonder, 1 national (team or national wonder: the national projects category),
        # 0 regular building (was True for every wonder)
        iClass = gc.getBuildingInfo(iBuilding).getBuildingClassType()
        if isWorldWonderClass(iClass):
            return 2
        if isTeamWonderClass(iClass) or isNationalWonderClass(iClass):
            return 1
        # Regular building
        return 0

    def getBuildingSortedList(self, iType):
        listBuildings = []
        iCount = 0
        for iBuilding in range(gc.getNumBuildingInfos()):  # Rhye
            if (
                self.getBuildingType(iBuilding) == iType
                and not gc.getBuildingInfo(iBuilding).isGraphicalOnly()
            ):
                # 3Miro: Plague not appear as building
                if iBuilding != PlagueType.PLAGUE:
                    listBuildings.append(iBuilding)
                    iCount += 1

        listSorted = [(0, 0)] * iCount
        iI = 0
        for iBuilding in listBuildings:
            listSorted[iI] = (gc.getBuildingInfo(iBuilding).getDescription(), iBuilding)
            iI += 1
        return listSorted

    # Will handle the input for this screen...
    def handleInput(self, inputClass):
        return 0
