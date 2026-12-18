## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
##
## Sevopedia
##   sevotastic.blogspot.com
##   sevotastic@yahoo.com
##


from CvPythonExtensions import *
import CvUtil
import CvScreenEnums
import string
from Core import text

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class CvPediaReligion:
    "Civilopedia Screen for Religions"

    def __init__(self, main):
        self.iReligion = -1
        self.top = main

        # HHG - start: common page layout (picture / effects / requires / Civilopedia text; was a 250 x 260 picture block with requires and effects beside it), every block as wide as the page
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
        self.ICON_SIZE = 64

        self.X_SPECIAL = X0
        self.Y_SPECIAL = self.Y_MAIN_PANE + self.H_MAIN_PANE + GAP
        self.W_SPECIAL = R - X0
        self.H_SPECIAL = 160

        # HHG: requires left | allows (buildings and units of the religion) right
        self.X_REQUIRES = X0
        self.Y_REQUIRES = self.Y_SPECIAL + self.H_SPECIAL + GAP
        self.W_REQUIRES = HALF
        self.H_REQUIRES = 110

        self.X_ALLOWS = X0 + HALF + GAP
        self.Y_ALLOWS = self.Y_REQUIRES
        self.W_ALLOWS = R - self.X_ALLOWS
        self.H_ALLOWS = self.H_REQUIRES

        self.X_TEXT = X0
        self.Y_TEXT = self.Y_REQUIRES + self.H_REQUIRES + GAP
        self.W_TEXT = R - X0
        self.H_TEXT = 700 - self.Y_TEXT
        # HHG - end

    # Screen construction function
    def interfaceScreen(self, iReligion):

        self.iReligion = iReligion

        self.top.deleteAllWidgets()

        screen = self.top.getScreen()

        bNotActive = not screen.isActive()
        if bNotActive:
            self.top.setPediaCommonWidgets()
            self.placeLinks()

        # Header...
        szHeader = (
            u"<font=4b>" + gc.getReligionInfo(self.iReligion).getDescription().upper() + u"</font>"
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
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_RELIGION,
            -1,
        )

        if self.top.iLastScreen != CvScreenEnums.PEDIA_RELIGION or bNotActive:
            if self.top.iLastScreen != CvScreenEnums.PEDIA_MAIN:
                self.placeLinks()
            self.top.iLastScreen = CvScreenEnums.PEDIA_RELIGION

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
            gc.getReligionInfo(self.iReligion).getButton(),
            self.X_ICON + self.W_ICON / 2 - self.ICON_SIZE / 2,
            self.Y_ICON + self.H_ICON / 2 - self.ICON_SIZE / 2,
            self.ICON_SIZE,
            self.ICON_SIZE,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        self.placeSpecial()
        self.placeRequires()
        self.placeAllows()
        self.placeText()

    def placeRequires(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_REQUIRES"),
            "",
            False,
            True,
            self.X_REQUIRES,
            self.Y_REQUIRES,
            self.W_REQUIRES,
            self.H_REQUIRES,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachLabel(panelName, "", "  ")

        iTech = gc.getReligionInfo(self.iReligion).getTechPrereq()
        if iTech > -1:
            screen.attachImageButton(
                panelName,
                "",
                gc.getTechInfo(iTech).getButton(),
                GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH,
                iTech,
                1,
                False,
            )

    # HHG - start: the religion's buildings (temple, monastery, cathedral, shrine, ...) and units (missionary, ...)
    def placeAllows(self):
        screen = self.top.getScreen()
        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_ALLOWS"),
            "",
            False,
            True,
            self.X_ALLOWS,
            self.Y_ALLOWS,
            self.W_ALLOWS,
            self.H_ALLOWS,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        screen.attachLabel(panelName, "", "  ")
        for iBuilding in range(gc.getNumBuildingInfos()):
            info = gc.getBuildingInfo(iBuilding)
            if (
                info.getPrereqReligion() == self.iReligion
                or info.getHolyCity() == self.iReligion
                or info.getReligionType() == self.iReligion
            ):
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
        for iUnit in range(gc.getNumUnitInfos()):
            info = gc.getUnitInfo(iUnit)
            if info.getPrereqReligion() == self.iReligion or info.getReligionSpreads(self.iReligion) > 0:
                screen.attachImageButton(
                    panelName,
                    "",
                    info.getButton(),
                    GenericButtonSizes.BUTTON_SIZE_CUSTOM,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_UNIT,
                    iUnit,
                    1,
                    False,
                )

    # HHG - end

    def placeSpecial(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_EFFECTS"),
            "",
            True,
            False,
            self.X_SPECIAL,
            self.Y_SPECIAL,
            self.W_SPECIAL,
            self.H_SPECIAL,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        listName = self.top.getNextWidgetName()
        screen.attachListBoxGFC(panelName, listName, "", TableStyles.TABLE_STYLE_EMPTY)
        screen.enableSelect(listName, False)

        szSpecialText = CyGameTextMgr().parseReligionInfo(self.iReligion, True)
        splitText = string.split(szSpecialText, "\n")
        for special in splitText:
            if len(special) != 0:
                screen.appendListBoxString(
                    listName, special, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
                )

    def placeText(self):

        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_CIVILOPEDIA_HISTORY"),  # HHG: block title (was untitled)
            "",
            True,
            True,
            self.X_TEXT,
            self.Y_TEXT,
            self.W_TEXT,
            self.H_TEXT,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        szText = gc.getReligionInfo(self.iReligion).getCivilopedia()
        screen.attachMultilineText(
            panelName, "Text", szText, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )

    def placeLinks(self):

        self.top.placeLinks()
        self.top.placeReligions()

    # Will handle the input for this screen...
    def handleInput(self, inputClass):
        return 0
