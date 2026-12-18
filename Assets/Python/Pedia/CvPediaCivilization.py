## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
##
## Sevopedia
##   sevotastic.blogspot.com
##   sevotastic@yahoo.com
##


from CvPythonExtensions import *
from Core import text  # HHG: block titles
import CvUtil
import CvScreenEnums

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class CvPediaCivilization:
    "Civilopedia Screen for Civilizations"

    def __init__(self, main):
        self.iCivilization = -1
        self.top = main

        # HHG - start: common page layout (flag + start year / unique power and goals / leaders | unique unit and building / history; was a tall flag column beside one text field, the leader and unit buttons commented out by Rhye), every block as wide as the page
        X0 = self.top.X_PEDIA_PAGE + 20
        R = self.top.W_SCREEN - 24
        GAP = 5
        HALF = (R - X0 - GAP) / 2

        self.X_MAIN_PANE = X0
        self.Y_MAIN_PANE = 55
        self.W_MAIN_PANE = R - X0
        self.H_MAIN_PANE = 116

        self.X_ICON = self.X_MAIN_PANE + 8
        self.Y_ICON = self.Y_MAIN_PANE + 8
        self.W_ICON = 100
        self.H_ICON = 100
        self.ICON_SIZE = 80

        # key facts: the first line of the civ info (start year)
        self.X_FACTS = self.X_ICON + self.W_ICON + 10
        self.Y_FACTS = self.Y_MAIN_PANE + 20
        self.W_FACTS = R - 10 - self.X_FACTS
        self.H_FACTS = 90

        # unique power and historical goals: the rest of the civ info
        self.X_TECH = X0
        self.Y_TECH = self.Y_MAIN_PANE + self.H_MAIN_PANE + GAP
        self.W_TECH = R - X0
        self.H_TECH = 205

        self.X_LEADER = X0
        self.Y_LEADER = self.Y_TECH + self.H_TECH + GAP
        self.W_LEADER = HALF
        self.H_LEADER = 110

        self.X_UNIT = X0 + HALF + GAP
        self.Y_UNIT = self.Y_LEADER
        self.W_UNIT = R - self.X_UNIT
        self.H_UNIT = 110

        self.X_TEXT = X0
        self.Y_TEXT = self.Y_LEADER + self.H_LEADER + GAP
        self.W_TEXT = R - X0
        self.H_TEXT = 700 - self.Y_TEXT
        # HHG - end

    # Screen construction function
    def interfaceScreen(self, iCivilization):

        self.iCivilization = iCivilization

        self.top.deleteAllWidgets()

        screen = self.top.getScreen()

        bNotActive = not screen.isActive()
        if bNotActive:
            self.top.setPediaCommonWidgets()

        # Header...
        szHeader = (
            u"<font=4b>"
            + gc.getCivilizationInfo(self.iCivilization).getDescription().upper()
            + u"</font>"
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
            -1,
            -1,
        )

        # Top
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
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_CIV,
            -1,
        )

        if self.top.iLastScreen != CvScreenEnums.PEDIA_CIVILIZATION or bNotActive:
            if self.top.iLastScreen != CvScreenEnums.PEDIA_MAIN:
                self.placeLinks()
            self.top.iLastScreen = CvScreenEnums.PEDIA_CIVILIZATION

        # Icon
        screen.addPanel(
            self.top.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_MAIN_PANE,
            self.Y_MAIN_PANE,
            self.W_MAIN_PANE,
            self.H_MAIN_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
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
            ArtFileMgr.getCivilizationArtInfo(
                gc.getCivilizationInfo(self.iCivilization).getArtDefineTag()
            ).getButton(),
            self.X_ICON + self.W_ICON / 2 - self.ICON_SIZE / 2,
            self.Y_ICON + self.H_ICON / 2 - self.ICON_SIZE / 2,
            self.ICON_SIZE,
            self.ICON_SIZE,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        self.placeTech()
        self.placeUnit()
        self.placeLeader()
        self.placeText()

        return

    def placeTech(self):
        # HHG: the civ info of the DLL split in two - its first line (start year) as key fact beside the flag, the rest
        # (unique unit and building, unique power, historical goals) as a full-width block (was one text field beside a
        # tall flag column; Rhye had replaced the free-techs block by it)
        screen = self.top.getScreen()

        szText = CyGameTextMgr().parseCivInfos(self.iCivilization, True)
        iBreak = szText.find(u"\n")
        if iBreak >= 0:
            szFacts = szText[:iBreak]
            szRest = szText[iBreak + 1 :]
        else:
            szFacts = u""
            szRest = szText

        screen.addMultilineText(
            self.top.getNextWidgetName(),
            u"<font=3>" + szFacts + u"</font>",
            self.X_FACTS,
            self.Y_FACTS,
            self.W_FACTS,
            self.H_FACTS,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_EFFECTS"),  # HHG: block title (was untitled)
            "",
            True,
            True,
            self.X_TECH,
            self.Y_TECH,
            self.W_TECH,
            self.H_TECH,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachMultilineText(
            panelName, "", szRest, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )

    def placeUnit(self):
        # HHG: buttons of the unique units and buildings (Rhye had commented out the unit block)
        screen = self.top.getScreen()
        civ = gc.getCivilizationInfo(self.iCivilization)

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_UNIQUE_UNIT_BUILDING"),
            "",
            False,
            True,
            self.X_UNIT,
            self.Y_UNIT,
            self.W_UNIT,
            self.H_UNIT,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachLabel(panelName, "", "  ")

        for iUnitClass in range(gc.getNumUnitClassInfos()):
            iUniqueUnit = civ.getCivilizationUnits(iUnitClass)
            iDefaultUnit = gc.getUnitClassInfo(iUnitClass).getDefaultUnitIndex()
            if iDefaultUnit > -1 and iUniqueUnit > -1 and iDefaultUnit != iUniqueUnit:
                screen.attachImageButton(
                    panelName,
                    "",
                    gc.getUnitInfo(iUniqueUnit).getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT,
                    iUniqueUnit,
                    1,
                    False,
                )

        for iBuildingClass in range(gc.getNumBuildingClassInfos()):
            iUniqueBuilding = civ.getCivilizationBuildings(iBuildingClass)
            iDefaultBuilding = gc.getBuildingClassInfo(iBuildingClass).getDefaultBuildingIndex()
            if iDefaultBuilding > -1 and iUniqueBuilding > -1 and iDefaultBuilding != iUniqueBuilding:
                screen.attachImageButton(
                    panelName,
                    "",
                    gc.getBuildingInfo(iUniqueBuilding).getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING,
                    iUniqueBuilding,
                    1,
                    False,
                )

    def placeLeader(self):
        # HHG: buttons of the civilization's leaders (Rhye had commented out the block)
        screen = self.top.getScreen()
        civ = gc.getCivilizationInfo(self.iCivilization)

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_CATEGORY_LEADER"),
            "",
            False,
            True,
            self.X_LEADER,
            self.Y_LEADER,
            self.W_LEADER,
            self.H_LEADER,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachLabel(panelName, "", "  ")

        for iLeader in range(gc.getNumLeaderHeadInfos()):
            if civ.isLeaders(iLeader):
                screen.attachImageButton(
                    panelName,
                    "",
                    gc.getLeaderHeadInfo(iLeader).getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_LEADER,
                    iLeader,
                    1,
                    False,
                )

    def placeText(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_CIVILOPEDIA_HISTORY"),  # HHG: titled like the other pages (was untitled)
            "",
            True,
            True,
            self.X_TEXT,
            self.Y_TEXT,
            self.W_TEXT,
            self.H_TEXT,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        szText = gc.getCivilizationInfo(self.iCivilization).getCivilopedia()
        screen.attachMultilineText(
            panelName, "Text", szText, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )

    def placeLinks(self):

        self.top.placeLinks()
        self.top.placeCivs()

    # Will handle the input for this screen...
    def handleInput(self, inputClass):
        return 0
