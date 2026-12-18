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

# globals
gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class CvPediaLeader:
    "Civilopedia Screen for Leaders"

    def __init__(self, main):
        self.iLeader = -1
        self.top = main

        # HHG - start: common page layout (leaderhead + key facts (civilization, preferred civic) / history; RFCE leaders have no traits; was a 325 x 390 leaderhead with the civ button beside it and the history below), every block as wide as the page
        X0 = self.top.X_PEDIA_PAGE + 20
        R = self.top.W_SCREEN - 24
        GAP = 5
        HALF = (R - X0 - GAP) / 2

        self.X_LEADERHEAD_PANE = X0
        self.Y_LEADERHEAD_PANE = 55
        self.W_LEADERHEAD_PANE = 220
        self.H_LEADERHEAD_PANE = 245
        self.W_LEADERHEAD = 210
        self.H_LEADERHEAD = 235
        self.X_LEADERHEAD = self.X_LEADERHEAD_PANE + (self.W_LEADERHEAD_PANE - self.W_LEADERHEAD) / 2
        self.Y_LEADERHEAD = self.Y_LEADERHEAD_PANE + (self.H_LEADERHEAD_PANE - self.H_LEADERHEAD) / 2 + 3

        # key facts beside the leaderhead: civilization, preferred civic
        self.X_FACTS = self.X_LEADERHEAD_PANE + self.W_LEADERHEAD_PANE + GAP
        self.Y_FACTS = self.Y_LEADERHEAD_PANE
        self.W_FACTS = R - self.X_FACTS
        self.H_FACTS = self.H_LEADERHEAD_PANE

        self.W_CIV = 64
        self.H_CIV = 64
        self.X_CIV = self.X_FACTS + 15
        self.Y_CIV = self.Y_FACTS + 20

        self.X_CIVIC = self.X_CIV
        self.Y_CIVIC = self.Y_CIV + self.H_CIV + 40

        # traits block (switched off by Rhye: RFCE leaders have no traits) - in the lower part of the key facts
        self.X_TRAITS = self.X_FACTS
        self.Y_TRAITS = self.Y_CIVIC + self.H_CIV + 5
        self.W_TRAITS = self.W_FACTS
        self.H_TRAITS = self.Y_FACTS + self.H_FACTS - self.Y_TRAITS

        self.X_HISTORY = X0
        self.Y_HISTORY = self.Y_LEADERHEAD_PANE + self.H_LEADERHEAD_PANE + GAP
        self.W_HISTORY = R - X0
        self.H_HISTORY = 700 - self.Y_HISTORY
        # HHG - end

    # Screen construction function
    def interfaceScreen(self, iLeader):

        self.iLeader = iLeader
        self.top.deleteAllWidgets()
        screen = self.top.getScreen()

        bNotActive = not screen.isActive()
        if bNotActive:
            self.top.setPediaCommonWidgets()

        # Header...
        szHeader = (
            u"<font=4b>" + gc.getLeaderHeadInfo(self.iLeader).getDescription().upper() + u"</font>"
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
            CivilopediaPageTypes.CIVILOPEDIA_PAGE_LEADER,
            -1,
        )

        if self.top.iLastScreen != CvScreenEnums.PEDIA_LEADER or bNotActive:
            if self.top.iLastScreen != CvScreenEnums.PEDIA_MAIN:
                self.placeLinks()
            self.top.iLastScreen = CvScreenEnums.PEDIA_LEADER

        # Leaderhead
        leaderPanelWidget = self.top.getNextWidgetName()
        screen.addPanel(
            leaderPanelWidget,
            "",
            "",
            True,
            True,
            self.X_LEADERHEAD_PANE,
            self.Y_LEADERHEAD_PANE,
            self.W_LEADERHEAD_PANE,
            self.H_LEADERHEAD_PANE,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        self.leaderWidget = self.top.getNextWidgetName()
        screen.addLeaderheadGFC(
            self.leaderWidget,
            self.iLeader,
            AttitudeTypes.ATTITUDE_PLEASED,
            self.X_LEADERHEAD,
            self.Y_LEADERHEAD,
            self.W_LEADERHEAD,
            self.H_LEADERHEAD,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        self.placeHistory()
        self.placeCiv()
        self.placeCivic()  # HHG: back as a key fact beside the leaderhead (Rhye had switched the civic block off)
        # self.placeTraits() #Rhye - RFCE leaders have no traits

    def placeCiv(self):
        # HHG: key-facts block beside the leaderhead with the civilization's flag and name (was the flag alone)
        screen = self.top.getScreen()
        screen.addPanel(
            self.top.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_FACTS,
            self.Y_FACTS,
            self.W_FACTS,
            self.H_FACTS,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        for iCiv in range(gc.getNumCivilizationInfos()):
            civ = gc.getCivilizationInfo(iCiv)
            if civ.isLeaders(self.iLeader):
                screen.setImageButton(
                    self.top.getNextWidgetName(),
                    civ.getButton(),
                    self.X_CIV,
                    self.Y_CIV,
                    self.W_CIV,
                    self.H_CIV,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV,
                    iCiv,
                    1,
                )
                screen.setText(
                    self.top.getNextWidgetName(),
                    "",
                    u"<font=3>" + civ.getShortDescription(0) + u"</font>",
                    CvUtil.FONT_LEFT_JUSTIFY,
                    self.X_CIV + self.W_CIV + 12,
                    self.Y_CIV + 20,
                    0,
                    FontTypes.TITLE_FONT,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV,
                    iCiv,
                    1,
                )
                break

    def placeTraits(self):
        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_PEDIA_TRAITS"),
            "",
            True,
            False,
            self.X_TRAITS,
            self.Y_TRAITS,
            self.W_TRAITS,
            self.H_TRAITS,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        listName = self.top.getNextWidgetName()

        szSpecialText = CyGameTextMgr().parseLeaderTraits(self.iLeader, -1, False, True)
        screen.addMultilineText(
            listName,
            szSpecialText,
            self.X_TRAITS + 5,
            self.Y_TRAITS + 5,
            self.W_TRAITS - 10,
            self.H_TRAITS - 10,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

    def placeCivic(self):
        # HHG: preferred civic as a key fact below the civilization (was an own block, switched off by Rhye); only shown
        # for the leaders that have one
        screen = self.top.getScreen()
        iCivic = gc.getLeaderHeadInfo(self.iLeader).getFavoriteCivic()
        if iCivic == -1:
            return
        screen.setLabel(
            self.top.getNextWidgetName(),
            "",
            text("TXT_KEY_PEDIA_FAV_CIVIC"),
            CvUtil.FONT_LEFT_JUSTIFY,
            self.X_CIVIC,
            self.Y_CIVIC - 25,
            0,
            FontTypes.GAME_FONT,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )
        screen.setImageButton(
            self.top.getNextWidgetName(),
            gc.getCivicInfo(iCivic).getButton(),
            self.X_CIVIC,
            self.Y_CIVIC,
            self.W_CIV,
            self.H_CIV,
            WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC,
            iCivic,
            1,
        )
        screen.setText(
            self.top.getNextWidgetName(),
            "",
            u"<font=3>" + gc.getCivicInfo(iCivic).getDescription() + u"</font>",
            CvUtil.FONT_LEFT_JUSTIFY,
            self.X_CIVIC + self.W_CIV + 12,
            self.Y_CIVIC + 20,
            0,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC,
            iCivic,
            1,
        )

    def placeHistory(self):
        screen = self.top.getScreen()

        panelName = self.top.getNextWidgetName()
        screen.addPanel(
            panelName,
            text("TXT_KEY_CIVILOPEDIA_HISTORY"),  # HHG: block title (was untitled)
            "",
            True,
            True,
            self.X_HISTORY,
            self.Y_HISTORY,
            self.W_HISTORY,
            self.H_HISTORY,
            PanelStyles.PANEL_STYLE_BLUE50,
        )

        historyTextName = self.top.getNextWidgetName()
        CivilopediaText = gc.getLeaderHeadInfo(self.iLeader).getCivilopedia()
        CivilopediaText = u"<font=2>" + CivilopediaText + u"</font>"
        screen.attachMultilineText(
            panelName,
            historyTextName,
            CivilopediaText,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

    def placeLinks(self):

        self.top.placeLinks()
        self.top.placeLeaders()

    # Will handle the input for this screen...
    def handleInput(self, inputClass):
        if inputClass.getData() == int(InputTypes.KB_RETURN) or inputClass.getData() == int(
            InputTypes.KB_ESCAPE
        ):
            self.top.getScreen().hideScreen()
            return 1
        if inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED:
            if inputClass.getFunctionName() == self.LEADER_WIDGET:
                if inputClass.getFlags() & MouseFlags.MOUSE_LBUTTONUP:
                    self.top.getScreen().performLeaderheadAction(self.LEADER_WIDGET, 0)
        return 0
