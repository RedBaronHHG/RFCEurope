## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
##
## Sevopedia
##   sevotastic.blogspot.com
##   sevotastic@yahoo.com
##


from CvPythonExtensions import *
from Core import text
import CvUtil
import CvScreenEnums
import string

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class CvPediaFeature:
    "Civilopedia Screen for Terrain Features"

    def __init__(self, main):
        self.iFeature = -1
        self.top = main

        # HHG - start: common page layout (picture + yields / effects / Civilopedia text; was indented by 50 and ending 74 before the border, icon 150), every block as wide as the page
        X0 = self.top.X_PEDIA_PAGE + 20
        R = self.top.W_SCREEN - 24
        GAP = 5
        HALF = (R - X0 - GAP) / 2

        self.X_ICON_PANE = X0
        self.Y_ICON_PANE = self.top.Y_PEDIA_PAGE + 4
        self.W_ICON_PANE = R - X0
        self.H_ICON_PANE = 116

        self.X_ICON = self.X_ICON_PANE + 8
        self.Y_ICON = self.Y_ICON_PANE + 8
        self.W_ICON = 100
        self.H_ICON = 100
        self.ICON_SIZE = 64

        self.X_STATS_PANE = self.X_ICON + self.W_ICON + 10
        self.Y_STATS_PANE = self.Y_ICON_PANE + 20
        self.W_STATS_PANE = R - 10 - self.X_STATS_PANE
        self.H_STATS_PANE = 90

        self.X_SPECIAL_PANE = X0
        self.Y_SPECIAL_PANE = self.Y_ICON_PANE + self.H_ICON_PANE + GAP
        self.W_SPECIAL_PANE = R - X0
        self.H_SPECIAL_PANE = 150

        self.X_TEXT_PANE = X0
        self.Y_TEXT_PANE = self.Y_SPECIAL_PANE + self.H_SPECIAL_PANE + GAP
        self.W_TEXT_PANE = R - X0
        self.H_TEXT_PANE = 700 - self.Y_TEXT_PANE
        # HHG - end

    # Screen construction function
    def interfaceScreen(self, iFeature):

        self.iFeature = iFeature

        self.top.deleteAllWidgets()

        screen = self.top.getScreen()

        bNotActive = not screen.isActive()
        if bNotActive:
            self.top.setPediaCommonWidgets()

        # Header...
        szHeader = (
            u"<font=4b>" + gc.getFeatureInfo(self.iFeature).getDescription().upper() + u"</font>"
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
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_FEATURE,
            -1,
        )

        if self.top.iLastScreen != CvScreenEnums.PEDIA_FEATURE or bNotActive:
            if self.top.iLastScreen != CvScreenEnums.PEDIA_MAIN:
                self.placeLinks()
            self.top.iLastScreen = CvScreenEnums.PEDIA_FEATURE

        # Icon
        screen.addPanel(
            self.top.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_ICON_PANE,
            self.Y_ICON_PANE,
            self.W_ICON_PANE,
            self.H_ICON_PANE,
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
            gc.getFeatureInfo(self.iFeature).getButton(),
            self.X_ICON + self.W_ICON / 2 - self.ICON_SIZE / 2,
            self.Y_ICON + self.H_ICON / 2 - self.ICON_SIZE / 2,
            self.ICON_SIZE,
            self.ICON_SIZE,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )
        #         screen.addDDSGFC(self.top.getNextWidgetName(), gc.getFeatureInfo(self.iFeature).getButton(), self.X_ICON, self.Y_ICON, self.W_ICON, self.H_ICON, WidgetTypes.WIDGET_GENERAL, self.iFeature, -1 )

        self.placeStats()
        self.placeSpecial()
        self.placeText()

        return

    def placeStats(self):

        screen = self.top.getScreen()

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
        #         screen.addPanel( panelName, "", "", True, True, self.X_STATS_PANE, self.Y_STATS_PANE, self.W_STATS_PANE, self.H_STATS_PANE, PanelStyles.PANEL_STYLE_EMPTY )
        screen.enableSelect(panelName, False)

        for k in range(YieldTypes.NUM_YIELD_TYPES):
            iYieldChange = gc.getFeatureInfo(self.iFeature).getYieldChange(k)
            if iYieldChange != 0:
                if iYieldChange > 0:
                    sign = "+"
                else:
                    sign = ""

                szYield = u"%s: %s%i " % (
                    gc.getYieldInfo(k).getDescription().upper(),
                    sign,
                    iYieldChange,
                )

                screen.appendListBoxString(
                    panelName,
                    u"<font=3>" + szYield + (u"%c" % gc.getYieldInfo(k).getChar()) + u"</font>",
                    WidgetTypes.WIDGET_GENERAL,
                    0,
                    0,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

    #                 screen.attachTextGFC(panelName, "", szYield + (u"%c" % gc.getYieldInfo(k).getChar()), FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL, -1, -1)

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
        screen.attachListBoxGFC(panelName, listName, "", TableStyles.TABLE_STYLE_EMPTY)
        screen.enableSelect(listName, False)

        szSpecialText = CyGameTextMgr().getFeatureHelp(self.iFeature, True)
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
            text("TXT_KEY_PEDIA_DESCRIPTION"),
            "",
            True,
            True,
            self.X_TEXT_PANE,
            self.Y_TEXT_PANE,
            self.W_TEXT_PANE,
            self.H_TEXT_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        szText = gc.getFeatureInfo(self.iFeature).getCivilopedia()
        screen.attachMultilineText(
            panelName, "Text", szText, WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )

    def placeLinks(self):

        self.top.placeLinks()
        self.top.placeFeatures()

    # Will handle the input for this screen...
    def handleInput(self, inputClass):
        return 0
