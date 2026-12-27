## Sid Meier's Civilization 4
## Copyright Firaxis Games 2005
from CvPythonExtensions import *
from Core import (
    civilization,
    companies,
    civilizations,
    font_text,
    colortext,
    text,
    turn,
    year,
    cities,
    plots,  # HHG
)
from CoreTypes import (
    Building,
    City,
    Civ,
    Colony,
    Company,
    Project,
    ProvinceLevel,  # HHG
    ProvinceStatus,
    Religion,
    Specialist,
    Improvement,
    Bonus,
    Province,
    Technology,  # HHG
    Civic,  # HHG
    Wonder,  # HHG
    Modifier,  # HHG: Morocco UHV2 culture per turn
)
import CvUtil
import traceback  # HHG
import re  # HHG
from LocationsData import CITIES, COLONY_LOCATIONS
import PyHelpers
from RFCUtils import getNumberCargoShips, getMostAdvancedCiv
import Victory
import UniquePowers


# HHG - start: name keys with German case forms ("Osmanen:Die Osmanen:...") show all forms through text(); take the first
def nameText(key):
    return text(key).split(":")[0]


# HHG - end

PyPlayer = PyHelpers.PyPlayer

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()

VICTORY_CONDITION_SCREEN = 0
GAME_SETTINGS_SCREEN = 1
UN_RESOLUTION_SCREEN = 2
UN_MEMBERS_SCREEN = 3
COLONY_SCREEN = 4



# HHG: province colours of the goal lists and the map (held / partly held / foreign / no city)
STATE_HELD = 0
STATE_PART = 1
STATE_FOREIGN = 2
STATE_EMPTY = 3
STATE_UNKNOWN = 4  # HHG (user 2026-12-19): no known city and a land tile of the province never revealed
CITY_JUMP = 7800  # HHG: widget data of a goal city icon (data2 = index into lCityJumps)
PROVINCE_JUMP = 7803  # HHG: widget data of a clickable province name (data2 = province id)
HEADING_HELP = 7802  # HHG: widget data of a goal hint on a row label / the turn counter (data2 = index into Victory.lHeadingHelp)
SHARE_HELP = 7801  # HHG: widget data of a share bar (data2 = index into Victory.lShareBarHelp; CvGameUtils.getWidgetHelp)
STATE_RGB = {STATE_HELD: u"0,255,0", STATE_PART: u"255,215,0", STATE_FOREIGN: u"255,54,6", STATE_EMPTY: u"160,160,160", STATE_UNKNOWN: u"255,255,255"}
OWN_RGB = u"255,255,0"  # HHG: your own city / civ in ranking lines and value lists (COLOR_YELLOW, user 2026-12-11)
RANK_SEP = u" %c " % 183  # HHG: separator between the entries of a ranking line (Latin-1 middle dot)
STATE_MAP_COLOR = {STATE_HELD: "COLOR_GREEN", STATE_PART: "COLOR_YELLOW", STATE_FOREIGN: "COLOR_RED", STATE_EMPTY: "COLOR_GREY", STATE_UNKNOWN: "COLOR_WHITE"}
# HHG: religion colours of the split bars (-1 = no religion / pagan)
RELIGION_RGB = {
    Religion.PROTESTANTISM: (60, 110, 230),
    Religion.ISLAM: (40, 170, 60),
    Religion.CATHOLICISM: (235, 200, 50),
    Religion.ORTHODOXY: (160, 80, 200),
    Religion.JUDAISM: (90, 200, 230),
    -1: (150, 150, 150),
}

class CvVictoryScreen:
    "Keeps track of victory conditions"

    def __init__(self, screenId):
        self.screenId = screenId
        self.SCREEN_NAME = "VictoryScreen"
        self.DEBUG_DROPDOWN_ID = "VictoryScreenDropdownWidget"
        self.INTERFACE_ART_INFO = "TECH_BG"
        self.EXIT_AREA = "EXIT"
        self.EXIT_ID = "VictoryScreenExit"
        self.BACKGROUND_ID = "VictoryScreenBackground"
        self.HEADER_ID = "VictoryScreenHeader"
        self.COLONY_ID = "VictoryScreenColony"
        self.WIDGET_ID = "VictoryScreenWidget"
        self.VC_TAB_ID = "VictoryTabWidget"
        self.SETTINGS_TAB_ID = "SettingsTabWidget"
        self.UN_RESOLUTION_TAB_ID = "VotingTabWidget"
        self.UN_MEMBERS_TAB_ID = "MembersTabWidget"
        self.COLONY_TAB_ID = "ColonyTabWidget"
        self.SPACESHIP_SCREEN_BUTTON = 1234

        self.Z_BACKGROUND = -6.1
        self.Z_CONTROLS = self.Z_BACKGROUND - 0.2
        self.DZ = -0.2

        self.X_SCREEN = 500
        self.Y_SCREEN = 396
        self.W_SCREEN = 1024
        self.H_SCREEN = 768
        self.Y_TITLE = 12

        self.X_EXIT = 994
        self.Y_EXIT = 726

        self.X_AREA = 8
        self.Y_AREA = 58
        self.W_AREA = 1010
        self.H_AREA = 267

        self.TABLE_WIDTH_0 = 575
        self.TABLE_WIDTH_1 = 5
        self.TABLE_WIDTH_2 = 135
        self.TABLE_WIDTH_3 = 105
        self.TABLE_WIDTH_4 = 120
        self.TABLE_WIDTH_5 = 100

        self.TABLE2_WIDTH_0 = 740
        self.TABLE2_WIDTH_1 = 265

        self.X_LINK = 100
        self.DX_LINK = 220
        self.Y_LINK = 726
        self.MARGIN = 20

        self.SETTINGS_PANEL_X1 = 50
        self.SETTINGS_PANEL_X2 = 355
        self.SETTINGS_PANEL_X3 = 660
        self.SETTINGS_PANEL_Y = 150
        self.SETTINGS_PANEL_WIDTH = 300
        self.SETTINGS_PANEL_HEIGHT = 500

        self.nWidgetCount = 0
        # HHG: goal blocks (2026-12-11): heading above a blue box; in the box the state symbol as bullet and one text
        # block (list, progress, other texts, grey help last); see layoutGoals / drawCleanerVictoryConditions
        self.H_GOAL_ROW = 44  # HHG: was 50 (user 2026-12-18: room for a two-line province list, POL2)
        self.W_GOAL_BAR = 500
        self.H_GOAL_BAR = 27  # HHG: as RFC (was 24)
        self.GOAL_BUTTON_SIZE = 40  # HHG: was 46
        self.W_GOAL_BUTTON_STEP = 44  # HHG: one icon of the goal row incl. its gap (was 50)
        self.GOAL_CHAIN_SEP = u"<font=3>%c</font>" % 187  # HHG: separator in an icon chain (Latin-1 "double angle")
        self.W_GOAL_CHAIN_SEP = 24  # HHG: room for the separator
        self.X_GOAL_TEXT = 56  # HHG: text block of a goal box (right of the bullet)
        self.H_GOAL_LINE = 22  # HHG: one text line (game font ~20-22 px; was 18)
        self.H_PROV_LINE_STEP = 18  # HHG (user 2026-12-18): from one province list line to the wrapped next one
        self.Y_GOAL_BOX_PAD = 10  # HHG: margin above and below the lines of a goal box (was 6)
        self.H_GOAL_HEADING = 48  # HHG: heading panel: margin 2 + goal sentence 2 lines 44 + margin 2
        self.H_GOAL_GREY_LINE = 17  # HHG: one grey help line in the box (small font)
        self.X_COL2 = 220  # HHG: x of column 2 (sub-goals) in the box, set per language in layoutGoals
        self.H_GOAL_BOX = 114  # HHG: every goal box (user 2026-12-11): margin 10 + icon row 44 (was 50) + 2 text lines 44 + margin 10
        self.X_GOAL_BAR = 300  # HHG: every bar starts here in its box, as in RFC
        self.H_GOAL_GAP = 2  # HHG: between two goal blocks (was 6; user 2026-12-18: smaller with the title inside the box)
        self.W_GOAL_BAR2 = 340  # HHG: width of each bar when several stand side by side (two fit from x 300)
        self.H_AREA_VC_MIN = 60  # HHG: lowest victory condition table below the goal blocks (it must end above the bottom bar)
        self.Y_GOALS_TOP = 60  # HHG: below the top bar (0-55)
        self.H_UHV_TITLE = 26  # HHG (user 2026-12-18): title line of the historical victory above the goal blocks
        self.lGoalLayout = []
        self.dExtras = {}
        self.lCityJumps = []  # HHG
        self.lHelpTexts = ["", "", ""]
        self.iActivePlayer = -1
        self.bVoteTab = False

        self.iScreen = VICTORY_CONDITION_SCREEN

        self.X_UHV1 = 8
        self.Y_UHV1 = self.Y_AREA - 15  # HHG: UHV panels first, as in RFC and the other mods (was 334, below the table)
        self.W_UHV1 = 1010
        self.H_UHV1 = 129

        self.X_UHV2 = self.X_UHV1
        self.Y_UHV2 = self.Y_UHV1 + 127
        self.W_UHV2 = self.W_UHV1
        self.H_UHV2 = self.H_UHV1

        self.X_UHV3 = self.X_UHV1
        self.Y_UHV3 = self.Y_UHV2 + 127
        self.W_UHV3 = self.W_UHV1
        self.H_UHV3 = self.H_UHV1

        # HHG: victory condition table below the UHV panels (was at Y_AREA, above them); same height, same bottom edge
        self.Y_AREA_VC = self.Y_UHV3 + self.H_UHV3 + 2 + 15
        self.Y_TABLE_BOTTOM = self.Y_AREA_VC + self.H_AREA  # HHG: the table ends here; its top follows the goal blocks
        self.H_AREA_VC = self.H_AREA

    def getScreen(self):
        return CyGInterfaceScreen(self.SCREEN_NAME, self.screenId)

    def hideScreen(self):
        screen = self.getScreen()
        screen.hideScreen()

    def interfaceScreen(self):

        # Create a new screen
        screen = self.getScreen()
        if screen.isActive():
            return
        screen.setRenderInterfaceOnly(True)
        screen.showScreen(PopupStates.POPUPSTATE_IMMEDIATE, False)
        Victory.clearGoalProvinces()  # HHG: opening the screen removes a goal's map colouring

        self.iActivePlayer = CyGame().getActivePlayer()
        if self.iScreen == -1:
            self.iScreen = VICTORY_CONDITION_SCREEN

        # Set the background widget and exit button
        screen.addDDSGFC(
            self.BACKGROUND_ID,
            ArtFileMgr.getInterfaceArtInfo("MAINMENU_SLIDESHOW_LOAD").getPath(),
            0,
            0,
            self.W_SCREEN,
            self.H_SCREEN,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )
        screen.addPanel(
            "TechTopPanel",
            u"",
            u"",
            True,
            False,
            0,
            0,
            self.W_SCREEN,
            55,
            PanelStyles.PANEL_STYLE_TOPBAR,
        )
        screen.addPanel(
            "TechBottomPanel",
            u"",
            u"",
            True,
            False,
            0,
            713,
            self.W_SCREEN,
            55,
            PanelStyles.PANEL_STYLE_BOTTOMBAR,
        )
        screen.showWindowBackground(False)
        screen.setDimensions(screen.centerX(0), screen.centerY(0), self.W_SCREEN, self.H_SCREEN)
        screen.setText(
            self.EXIT_ID,
            "Background",
            u"<font=4>" + text("TXT_KEY_PEDIA_SCREEN_EXIT").upper() + "</font>",
            CvUtil.FONT_RIGHT_JUSTIFY,
            self.X_EXIT,
            self.Y_EXIT,
            self.Z_CONTROLS,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_CLOSE_SCREEN,
            -1,
            -1,
        )

        # Header...
        screen.setLabel(
            self.HEADER_ID,
            "Background",
            u"<font=4b>" + text("TXT_KEY_VICTORY_SCREEN_TITLE").upper() + u"</font>",
            CvUtil.FONT_CENTER_JUSTIFY,
            self.X_SCREEN,
            self.Y_TITLE,
            self.Z_CONTROLS,
            FontTypes.TITLE_FONT,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        if self.iScreen == VICTORY_CONDITION_SCREEN:
            self.showVictoryConditionScreen()
        elif self.iScreen == GAME_SETTINGS_SCREEN:
            self.showGameSettingsScreen()
        elif self.iScreen == UN_RESOLUTION_SCREEN:
            self.showVotingScreen()
        elif self.iScreen == UN_MEMBERS_SCREEN:
            self.showMembersScreen()
        elif self.iScreen == COLONY_SCREEN:
            self.showColoniesScreen()

    def drawTabs(self):
        screen = self.getScreen()

        xLink = self.X_LINK
        if self.iScreen != VICTORY_CONDITION_SCREEN:
            screen.setText(
                self.VC_TAB_ID,
                "",
                u"<font=4>" + text("TXT_KEY_MAIN_MENU_VICTORIES").upper() + "</font>",
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        else:
            screen.setText(
                self.VC_TAB_ID,
                "",
                u"<font=4>"
                + colortext("TXT_KEY_MAIN_MENU_VICTORIES", "COLOR_YELLOW").upper()
                + "</font>",
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        xLink += self.DX_LINK

        if self.iScreen != COLONY_SCREEN:
            screen.setText(
                self.COLONY_TAB_ID,
                "",
                font_text(text("TXT_KEY_UHV_COLONIES").upper(), fontsize=4),  # HHG: was the literal "Colonies"
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        else:
            screen.setText(
                self.COLONY_TAB_ID,
                "",
                font_text(colortext("TXT_KEY_UHV_COLONIES", "COLOR_YELLOW").upper(), fontsize=4),  # HHG: was the literal "Colonies"
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        xLink += self.DX_LINK

        if self.iScreen != GAME_SETTINGS_SCREEN:
            screen.setText(
                self.SETTINGS_TAB_ID,
                "",
                u"<font=4>" + text("TXT_KEY_MAIN_MENU_SETTINGS").upper() + "</font>",
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        else:
            screen.setText(
                self.SETTINGS_TAB_ID,
                "",
                u"<font=4>"
                + colortext("TXT_KEY_MAIN_MENU_SETTINGS", "COLOR_YELLOW").upper()
                + "</font>",
                CvUtil.FONT_CENTER_JUSTIFY,
                xLink,
                self.Y_LINK,
                0,
                FontTypes.TITLE_FONT,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
            )
        xLink += self.DX_LINK

        if self.bVoteTab:
            if self.iScreen != UN_RESOLUTION_SCREEN:
                screen.setText(
                    self.UN_RESOLUTION_TAB_ID,
                    "",
                    u"<font=4>" + text("TXT_KEY_VOTING_TITLE").upper() + "</font>",
                    CvUtil.FONT_CENTER_JUSTIFY,
                    xLink,
                    self.Y_LINK,
                    0,
                    FontTypes.TITLE_FONT,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                )
            else:
                screen.setText(
                    self.UN_RESOLUTION_TAB_ID,
                    "",
                    u"<font=4>"
                    + colortext("TXT_KEY_VOTING_TITLE", "COLOR_YELLOW").upper()
                    + "</font>",
                    CvUtil.FONT_CENTER_JUSTIFY,
                    xLink,
                    self.Y_LINK,
                    0,
                    FontTypes.TITLE_FONT,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                )
            xLink += self.DX_LINK

            if self.iScreen != UN_MEMBERS_SCREEN:
                screen.setText(
                    self.UN_MEMBERS_TAB_ID,
                    "",
                    u"<font=4>" + text("TXT_KEY_MEMBERS_TITLE").upper() + "</font>",
                    CvUtil.FONT_CENTER_JUSTIFY,
                    xLink,
                    self.Y_LINK,
                    0,
                    FontTypes.TITLE_FONT,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                )
            else:
                screen.setText(
                    self.UN_MEMBERS_TAB_ID,
                    "",
                    u"<font=4>"
                    + colortext("TXT_KEY_MEMBERS_TITLE", "COLOR_YELLOW").upper()
                    + "</font>",
                    CvUtil.FONT_CENTER_JUSTIFY,
                    xLink,
                    self.Y_LINK,
                    0,
                    FontTypes.TITLE_FONT,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                )
            xLink += self.DX_LINK

    def showVotingScreen(self):

        self.deleteAllWidgets()

        activePlayer = gc.getPlayer(self.iActivePlayer)
        iActiveTeam = activePlayer.getTeam()

        aiVoteBuildingClass = []
        for i in range(gc.getNumBuildingInfos()):
            for j in range(gc.getNumVoteSourceInfos()):
                if gc.getBuildingInfo(i).getVoteSourceType() == j:
                    iUNTeam = -1
                    bUnknown = True
                    for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
                        if (
                            gc.getTeam(iLoopTeam).isAlive()
                            and not gc.getTeam(iLoopTeam).isMinorCiv()
                            and not gc.getTeam(iLoopTeam).isBarbarian()
                        ):
                            if (
                                gc.getTeam(iLoopTeam).getBuildingClassCount(
                                    gc.getBuildingInfo(i).getBuildingClassType()
                                )
                                > 0
                            ):
                                iUNTeam = iLoopTeam
                                if (
                                    iLoopTeam == iActiveTeam
                                    or gc.getGame().isDebugMode()
                                    or gc.getTeam(activePlayer.getTeam()).isHasMet(iLoopTeam)
                                ):
                                    bUnknown = False
                                break

                    aiVoteBuildingClass.append(
                        (gc.getBuildingInfo(i).getBuildingClassType(), iUNTeam, bUnknown)
                    )

        if len(aiVoteBuildingClass) == 0:
            return

        screen = self.getScreen()

        screen.addPanel(
            self.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_AREA - 8,
            self.Y_AREA - 15,
            self.W_AREA + 20,
            self.H_AREA + 22,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        szTable = self.getNextWidgetName()
        screen.addTableControlGFC(
            szTable,
            2,
            self.X_AREA,
            self.Y_AREA,
            self.W_AREA,
            self.H_AREA,
            False,
            False,
            32,
            32,
            TableStyles.TABLE_STYLE_STANDARD,
        )
        screen.enableSelect(szTable, False)
        screen.setTableColumnHeader(szTable, 0, "", self.TABLE2_WIDTH_0)
        screen.setTableColumnHeader(szTable, 1, "", self.TABLE2_WIDTH_1)

        for (iVoteBuildingClass, iUNTeam, bUnknown) in aiVoteBuildingClass:
            iRow = screen.appendTableRow(szTable)
            screen.setTableText(
                szTable,
                0,
                iRow,
                text(
                    "TXT_KEY_VICTORY_SCREEN_ELECTION",
                    gc.getBuildingClassInfo(iVoteBuildingClass).getTextKey(),
                ),
                "",
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
                CvUtil.FONT_LEFT_JUSTIFY,
            )
            if iUNTeam != -1:
                if bUnknown:
                    szName = text("TXT_KEY_TOPCIVS_UNKNOWN")
                else:
                    # Rhye - start
                    szName = gc.getPlayer(iUNTeam).getCivilizationShortDescription(0)
                    # Rhye - end
                screen.setTableText(
                    szTable,
                    1,
                    iRow,
                    text("TXT_KEY_VICTORY_SCREEN_BUILT", szName),
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )
            else:
                screen.setTableText(
                    szTable,
                    1,
                    iRow,
                    text("TXT_KEY_VICTORY_SCREEN_NOT_BUILT"),
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

        for i in range(gc.getNumVoteSourceInfos()):
            if gc.getGame().canHaveSecretaryGeneral(i) and -1 != gc.getGame().getSecretaryGeneral(
                i
            ):
                iRow = screen.appendTableRow(szTable)
                screen.setTableText(
                    szTable,
                    0,
                    iRow,
                    gc.getVoteSourceInfo(i).getSecretaryGeneralText(),
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )
                screen.setTableText(
                    szTable,
                    1,
                    iRow,
                    gc.getPlayer(
                        gc.getGame().getSecretaryGeneral(i)
                    ).getCivilizationShortDescription(0),
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

            for iLoop in range(gc.getNumVoteInfos()):
                if gc.getGame().countPossibleVote(iLoop, i) > 0:
                    info = gc.getVoteInfo(iLoop)
                    if gc.getGame().isChooseElection(iLoop):
                        iRow = screen.appendTableRow(szTable)
                        screen.setTableText(
                            szTable,
                            0,
                            iRow,
                            info.getDescription(),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        if gc.getGame().isVotePassed(iLoop):
                            screen.setTableText(
                                szTable,
                                1,
                                iRow,
                                text("TXT_KEY_POPUP_PASSED"),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        else:
                            screen.setTableText(
                                szTable,
                                1,
                                iRow,
                                text(
                                    "TXT_KEY_POPUP_ELECTION_OPTION",
                                    u"",
                                    gc.getGame().getVoteRequired(iLoop, i),
                                    gc.getGame().countPossibleVote(iLoop, i),
                                ),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )

        self.drawTabs()

    def showMembersScreen(self):

        self.deleteAllWidgets()

        activePlayer = gc.getPlayer(self.iActivePlayer)
        iActiveTeam = activePlayer.getTeam()

        screen = self.getScreen()

        screen.addPanel(
            self.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_AREA - 8,
            self.Y_AREA - 15,
            self.W_AREA + 20,
            self.H_AREA + 22,
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        szTable = self.getNextWidgetName()
        screen.addTableControlGFC(
            szTable,
            2,
            self.X_AREA,
            self.Y_AREA,
            self.W_AREA,
            self.H_AREA,
            False,
            False,
            32,
            32,
            TableStyles.TABLE_STYLE_STANDARD,
        )
        screen.enableSelect(szTable, False)
        screen.setTableColumnHeader(szTable, 0, "", self.TABLE2_WIDTH_0)
        screen.setTableColumnHeader(szTable, 1, "", self.TABLE2_WIDTH_1)

        for i in range(gc.getNumVoteSourceInfos()):
            if gc.getGame().isDiploVote(i):
                kVoteSource = gc.getVoteSourceInfo(i)
                iRow = screen.appendTableRow(szTable)
                screen.setTableText(
                    szTable,
                    0,
                    iRow,
                    u"<font=4b>" + kVoteSource.getDescription().upper() + u"</font>",
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )
                if gc.getGame().getVoteSourceReligion(i) != -1:
                    screen.setTableText(
                        szTable,
                        1,
                        iRow,
                        gc.getReligionInfo(gc.getGame().getVoteSourceReligion(i)).getDescription(),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

                iSecretaryGeneralVote = -1
                if gc.getGame().canHaveSecretaryGeneral(
                    i
                ) and -1 != gc.getGame().getSecretaryGeneral(i):
                    for j in range(gc.getNumVoteInfos()):
                        if gc.getVoteInfo(j).isVoteSourceType(i):
                            if gc.getVoteInfo(j).isSecretaryGeneral():
                                iSecretaryGeneralVote = j
                                break

                for j in range(gc.getMAX_PLAYERS()):
                    if gc.getPlayer(j).isAlive() and gc.getTeam(iActiveTeam).isHasMet(
                        gc.getPlayer(j).getTeam()
                    ):
                        szPlayerText = gc.getPlayer(j).getCivilizationShortDescription(0)  # Rhye
                        if -1 != iSecretaryGeneralVote:
                            szPlayerText += text(
                                "TXT_KEY_VICTORY_SCREEN_PLAYER_VOTES",
                                gc.getPlayer(j).getVotes(iSecretaryGeneralVote, i),
                            )
                        if (
                            gc.getGame().canHaveSecretaryGeneral(i)
                            and gc.getGame().getSecretaryGeneral(i) == gc.getPlayer(j).getTeam()
                        ):
                            iRow = screen.appendTableRow(szTable)
                            screen.setTableText(
                                szTable,
                                0,
                                iRow,
                                szPlayerText,
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            screen.setTableText(
                                szTable,
                                1,
                                iRow,
                                gc.getVoteSourceInfo(i).getSecretaryGeneralText(),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        elif gc.getPlayer(j).isFullMember(i):
                            iRow = screen.appendTableRow(szTable)
                            screen.setTableText(
                                szTable,
                                0,
                                iRow,
                                szPlayerText,
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            screen.setTableText(
                                szTable,
                                1,
                                iRow,
                                text("TXT_KEY_VOTESOURCE_FULL_MEMBER"),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        elif gc.getPlayer(j).isVotingMember(i):
                            iRow = screen.appendTableRow(szTable)
                            screen.setTableText(
                                szTable,
                                0,
                                iRow,
                                szPlayerText,
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            screen.setTableText(
                                szTable,
                                1,
                                iRow,
                                text("TXT_KEY_VOTESOURCE_VOTING_MEMBER"),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )

                iRow = screen.appendTableRow(szTable)

        self.drawTabs()

    def showColoniesScreen(self):
        screen = self.getScreen()
        self.BACKGROUND_ID = self.getNextWidgetName()

        screen.addDDSGFC(
            self.BACKGROUND_ID,
            ArtFileMgr.getInterfaceArtInfo("MAINMENU_COLONIES").getPath(),
            0,
            50,
            1024,
            670,
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
        )

        self.aaColoniesBuilt = []
        self.iNumColonies = 0
        # Loop through players to determine Projects and place flags in Europe
        for civ in civilizations().main():
            aiTeamsUsed = []
            if civ.teamtype not in aiTeamsUsed:
                aiTeamsUsed.append(civ.teamtype)
                self.home_flag = self.getNextWidgetName()
                x, y = civ.location.home_colony
                screen.addFlagWidgetGFC(
                    self.home_flag,
                    x - 40,
                    y - 20,
                    80,
                    80,
                    civ.id,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                )
                for col in Colony:
                    for _ in range(civ.team.getProjectCount(col)):
                        self.aaColoniesBuilt.append([col, civ.id])
                        self.iNumColonies += 1

        # Loop through to place flags first (so flags are all "under" the colony dots)
        for col in Colony:
            builtcount = 0
            possible = 1
            for colony in self.aaColoniesBuilt:
                if col == colony[0]:
                    self.flag = self.getNextWidgetName()
                    screen.addFlagWidgetGFC(
                        self.flag,
                        COLONY_LOCATIONS[col][0] - 35 + 20 * builtcount,
                        COLONY_LOCATIONS[col][1] - 20,
                        80,
                        80,
                        colony[1],
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                    )
                    builtcount += 1

        # Loop through to place dots
        for col in Colony:
            builtcount = 0
            possible = 1
            for colony in self.aaColoniesBuilt:
                if col == colony[0]:
                    mark1 = self.getNextWidgetName()
                    try:
                        screen.addDDSGFC(
                            mark1,
                            ArtFileMgr.getInterfaceArtInfo("MASK_" + str(colony[1])).getPath(),
                            COLONY_LOCATIONS[col][0] - 5 + 20 * builtcount,
                            COLONY_LOCATIONS[col][1] + 45,
                            20,
                            20,
                            WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT,
                            col,
                            -1,
                        )
                    except AttributeError:
                        screen.addDDSGFC(
                            mark1,
                            ArtFileMgr.getInterfaceArtInfo("MASK_OTHER").getPath(),
                            COLONY_LOCATIONS[col][0] - 5 + 20 * builtcount,
                            COLONY_LOCATIONS[col][1] + 45,
                            20,
                            20,
                            WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT,
                            col,
                            -1,
                        )
                    builtcount += 1
            if col in [Colony.CHINA, Colony.INDIA]:
                possible = 3
            for n in range(builtcount, possible):
                screen.addDDSGFC(
                    self.getNextWidgetName(),
                    ArtFileMgr.getInterfaceArtInfo("MASK_BLANK").getPath(),
                    COLONY_LOCATIONS[col][0] - 5 + 25 * n,
                    COLONY_LOCATIONS[col][1] + 45,
                    20,
                    20,
                    WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT,
                    col,
                    -1,
                )

        self.drawTabs()

    def showGameSettingsScreen(self):

        self.deleteAllWidgets()
        screen = self.getScreen()

        activePlayer = gc.getPlayer(self.iActivePlayer)

        szSettingsPanel = self.getNextWidgetName()
        screen.addPanel(
            szSettingsPanel,
            text("TXT_KEY_MAIN_MENU_SETTINGS").upper(),
            "",
            True,
            True,
            self.SETTINGS_PANEL_X1,
            self.SETTINGS_PANEL_Y - 10,
            self.SETTINGS_PANEL_WIDTH,
            self.SETTINGS_PANEL_HEIGHT,
            PanelStyles.PANEL_STYLE_MAIN,
        )
        szSettingsTable = self.getNextWidgetName()
        screen.addListBoxGFC(
            szSettingsTable,
            "",
            self.SETTINGS_PANEL_X1 + self.MARGIN,
            self.SETTINGS_PANEL_Y + self.MARGIN,
            self.SETTINGS_PANEL_WIDTH - 2 * self.MARGIN,
            self.SETTINGS_PANEL_HEIGHT - 2 * self.MARGIN,
            TableStyles.TABLE_STYLE_EMPTY,
        )
        screen.enableSelect(szSettingsTable, False)

        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_LEADER_CIV_DESCRIPTION",
                activePlayer.getNameKey(),
                activePlayer.getCivilizationShortDescriptionKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        # Absinthe: no leader traits
        # screen.appendListBoxStringNoUpdate(szSettingsTable, u"     (" + CyGameTextMgr().parseLeaderTraits(activePlayer.getLeaderType(), activePlayer.getCivilizationType(), True, False) + ")", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable, " ", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_DIFFICULTY",
                gc.getHandicapInfo(activePlayer.getHandicapType()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable, " ", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            gc.getMap().getMapScriptName(),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_MAP_SIZE",
                gc.getWorldInfo(gc.getMap().getWorldSize()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_CLIMATE",
                gc.getClimateInfo(gc.getMap().getClimate()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_SEA_LEVEL",
                gc.getSeaLevelInfo(gc.getMap().getSeaLevel()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable, " ", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_STARTING_ERA",
                gc.getEraInfo(gc.getGame().getStartEra()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )
        screen.appendListBoxStringNoUpdate(
            szSettingsTable,
            text(
                "TXT_KEY_SETTINGS_GAME_SPEED",
                gc.getGameSpeedInfo(gc.getGame().getGameSpeedType()).getTextKey(),
            ),
            WidgetTypes.WIDGET_GENERAL,
            -1,
            -1,
            CvUtil.FONT_LEFT_JUSTIFY,
        )

        screen.updateListBox(szSettingsTable)

        szOptionsPanel = self.getNextWidgetName()
        screen.addPanel(
            szOptionsPanel,
            text("TXT_KEY_MAIN_MENU_CUSTOM_SETUP_OPTIONS").upper(),
            "",
            True,
            True,
            self.SETTINGS_PANEL_X2,
            self.SETTINGS_PANEL_Y - 10,
            self.SETTINGS_PANEL_WIDTH,
            self.SETTINGS_PANEL_HEIGHT,
            PanelStyles.PANEL_STYLE_MAIN,
        )
        szOptionsTable = self.getNextWidgetName()
        screen.addListBoxGFC(
            szOptionsTable,
            "",
            self.SETTINGS_PANEL_X2 + self.MARGIN,
            self.SETTINGS_PANEL_Y + self.MARGIN,
            self.SETTINGS_PANEL_WIDTH - 2 * self.MARGIN,
            self.SETTINGS_PANEL_HEIGHT - 2 * self.MARGIN,
            TableStyles.TABLE_STYLE_EMPTY,
        )
        screen.enableSelect(szOptionsTable, False)

        for i in range(GameOptionTypes.NUM_GAMEOPTION_TYPES):
            if gc.getGame().isOption(i):
                screen.appendListBoxStringNoUpdate(
                    szOptionsTable,
                    gc.getGameOptionInfo(i).getDescription(),
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

        if gc.getGame().isOption(GameOptionTypes.GAMEOPTION_ADVANCED_START):
            szNumPoints = u"%s %d" % (
                text("TXT_KEY_ADVANCED_START_POINTS"),
                gc.getGame().getNumAdvancedStartPoints(),
            )
            screen.appendListBoxStringNoUpdate(
                szOptionsTable,
                szNumPoints,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        if gc.getGame().isGameMultiPlayer():
            for i in range(gc.getNumMPOptionInfos()):
                if gc.getGame().isMPOption(i):
                    screen.appendListBoxStringNoUpdate(
                        szOptionsTable,
                        gc.getMPOptionInfo(i).getDescription(),
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

            if gc.getGame().getMaxTurns() > 0:
                szMaxTurns = u"%s %d" % (
                    text("TXT_KEY_TURN_LIMIT_TAG"),
                    gc.getGame().getMaxTurns(),
                )
                screen.appendListBoxStringNoUpdate(
                    szOptionsTable,
                    szMaxTurns,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

            if gc.getGame().getMaxCityElimination() > 0:
                szMaxCityElimination = u"%s %d" % (
                    text("TXT_KEY_CITY_ELIM_TAG"),
                    gc.getGame().getMaxCityElimination(),
                )
                screen.appendListBoxStringNoUpdate(
                    szOptionsTable,
                    szMaxCityElimination,
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

        if gc.getGame().hasSkippedSaveChecksum():
            screen.appendListBoxStringNoUpdate(
                szOptionsTable,
                "Skipped Checksum",
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
                CvUtil.FONT_LEFT_JUSTIFY,
            )

        screen.updateListBox(szOptionsTable)

        szCivsPanel = self.getNextWidgetName()
        screen.addPanel(
            szCivsPanel,
            text("TXT_KEY_RIVALS_MET").upper(),
            "",
            True,
            True,
            self.SETTINGS_PANEL_X3,
            self.SETTINGS_PANEL_Y - 10,
            self.SETTINGS_PANEL_WIDTH,
            self.SETTINGS_PANEL_HEIGHT,
            PanelStyles.PANEL_STYLE_MAIN,
        )

        szCivsTable = self.getNextWidgetName()
        screen.addListBoxGFC(
            szCivsTable,
            "",
            self.SETTINGS_PANEL_X3 + self.MARGIN,
            self.SETTINGS_PANEL_Y + self.MARGIN,
            self.SETTINGS_PANEL_WIDTH - 2 * self.MARGIN,
            self.SETTINGS_PANEL_HEIGHT - 2 * self.MARGIN,
            TableStyles.TABLE_STYLE_EMPTY,
        )
        screen.enableSelect(szCivsTable, False)

        for iLoopPlayer in range(gc.getMAX_CIV_PLAYERS()):
            player = gc.getPlayer(iLoopPlayer)
            if (
                player.isEverAlive()
                and iLoopPlayer != self.iActivePlayer
                and (
                    gc.getTeam(player.getTeam()).isHasMet(activePlayer.getTeam())
                    or gc.getGame().isDebugMode()
                )
                and not player.isBarbarian()
                and not player.isMinorCiv()
            ):
                screen.appendListBoxStringNoUpdate(
                    szCivsTable,
                    text(
                        "TXT_KEY_LEADER_CIV_DESCRIPTION",
                        player.getNameKey(),
                        player.getCivilizationShortDescriptionKey(),
                    ),
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )
                # Absinthe: no leader traits
                # screen.appendListBoxStringNoUpdate(szCivsTable, u"     (" + CyGameTextMgr().parseLeaderTraits(player.getLeaderType(), player.getCivilizationType(), True, False) + ")", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )
                # screen.appendListBoxStringNoUpdate(szCivsTable, " ", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY )

        screen.updateListBox(szCivsTable)

        self.drawTabs()

    def showVictoryConditionScreen(self):

        activePlayer = PyHelpers.PyPlayer(self.iActivePlayer)
        iActiveTeam = gc.getPlayer(self.iActivePlayer).getTeam()

        # Conquest
        nRivals = -1
        for i in range(gc.getMAX_CIV_TEAMS()):
            if (
                gc.getTeam(i).isAlive()
                and not gc.getTeam(i).isMinorCiv()
                and not gc.getTeam(i).isBarbarian()
            ):
                nRivals += 1

        # Population
        totalPop = gc.getGame().getTotalPopulation()
        ourPop = activePlayer.getTeam().getTotalPopulation()
        if totalPop > 0:
            popPercent = (ourPop * 100.0) / totalPop
        else:
            popPercent = 0.0

        iBestPopTeam = -1
        bestPop = 0
        for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
            if (
                gc.getTeam(iLoopTeam).isAlive()
                and not gc.getTeam(iLoopTeam).isMinorCiv()
                and not gc.getTeam(iLoopTeam).isBarbarian()
            ):
                if iLoopTeam != iActiveTeam and (
                    activePlayer.getTeam().isHasMet(iLoopTeam) or gc.getGame().isDebugMode()
                ):
                    teamPop = gc.getTeam(iLoopTeam).getTotalPopulation()
                    if teamPop > bestPop:
                        bestPop = teamPop
                        iBestPopTeam = iLoopTeam

        # Score
        ourScore = gc.getGame().getTeamScore(iActiveTeam)

        iBestScoreTeam = -1
        bestScore = 0
        for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
            if (
                gc.getTeam(iLoopTeam).isAlive()
                and not gc.getTeam(iLoopTeam).isMinorCiv()
                and not gc.getTeam(iLoopTeam).isBarbarian()
            ):
                if iLoopTeam != iActiveTeam and (
                    activePlayer.getTeam().isHasMet(iLoopTeam) or gc.getGame().isDebugMode()
                ):
                    teamScore = gc.getGame().getTeamScore(iLoopTeam)
                    if teamScore > bestScore:
                        bestScore = teamScore
                        iBestScoreTeam = iLoopTeam

        # Land Area
        totalLand = gc.getMap().getLandPlots()
        ourLand = activePlayer.getTeam().getTotalLand()
        if totalLand > 0:
            landPercent = (ourLand * 100.0) / totalLand
        else:
            landPercent = 0.0

        iBestLandTeam = -1
        bestLand = 0
        for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
            if (
                gc.getTeam(iLoopTeam).isAlive()
                and not gc.getTeam(iLoopTeam).isMinorCiv()
                and not gc.getTeam(iLoopTeam).isBarbarian()
            ):
                if iLoopTeam != iActiveTeam and (
                    activePlayer.getTeam().isHasMet(iLoopTeam) or gc.getGame().isDebugMode()
                ):
                    teamLand = gc.getTeam(iLoopTeam).getTotalLand()
                    if teamLand > bestLand:
                        bestLand = teamLand
                        iBestLandTeam = iLoopTeam

        # Religion
        iOurReligion = -1
        ourReligionPercent = 0
        for iLoopReligion in range(gc.getNumReligionInfos()):
            if activePlayer.getTeam().hasHolyCity(iLoopReligion):
                religionPercent = gc.getGame().calculateReligionPercent(iLoopReligion)
                if religionPercent > ourReligionPercent:
                    ourReligionPercent = religionPercent
                    iOurReligion = iLoopReligion

        iBestReligion = -1
        bestReligionPercent = 0
        for iLoopReligion in range(gc.getNumReligionInfos()):
            if iLoopReligion != iOurReligion:
                religionPercent = gc.getGame().calculateReligionPercent(iLoopReligion)
                if religionPercent > bestReligionPercent:
                    bestReligionPercent = religionPercent
                    iBestReligion = iLoopReligion

        # Total Culture
        ourCulture = activePlayer.getTeam().countTotalCulture()

        iBestCultureTeam = -1
        bestCulture = 0
        for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
            if (
                gc.getTeam(iLoopTeam).isAlive()
                and not gc.getTeam(iLoopTeam).isMinorCiv()
                and not gc.getTeam(iLoopTeam).isBarbarian()
            ):
                if iLoopTeam != iActiveTeam and (
                    activePlayer.getTeam().isHasMet(iLoopTeam) or gc.getGame().isDebugMode()
                ):
                    teamCulture = gc.getTeam(iLoopTeam).countTotalCulture()
                    if teamCulture > bestCulture:
                        bestCulture = teamCulture
                        iBestCultureTeam = iLoopTeam

        # Vote
        aiVoteBuildingClass = []
        for i in range(gc.getNumBuildingInfos()):
            for j in range(gc.getNumVoteSourceInfos()):
                if gc.getBuildingInfo(i).getVoteSourceType() == j:
                    iUNTeam = -1
                    bUnknown = True
                    for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
                        if (
                            gc.getTeam(iLoopTeam).isAlive()
                            and not gc.getTeam(iLoopTeam).isMinorCiv()
                            and not gc.getTeam(iLoopTeam).isBarbarian()
                        ):
                            if (
                                gc.getTeam(iLoopTeam).getBuildingClassCount(
                                    gc.getBuildingInfo(i).getBuildingClassType()
                                )
                                > 0
                            ):
                                iUNTeam = iLoopTeam
                                if (
                                    iLoopTeam == iActiveTeam
                                    or gc.getGame().isDebugMode()
                                    or activePlayer.getTeam().isHasMet(iLoopTeam)
                                ):
                                    bUnknown = False
                                break

                    aiVoteBuildingClass.append(
                        (gc.getBuildingInfo(i).getBuildingClassType(), iUNTeam, bUnknown)
                    )

        self.bVoteTab = len(aiVoteBuildingClass) > 0

        self.deleteAllWidgets()
        screen = self.getScreen()
        self.layoutGoals()  # HHG: the goal blocks first; the table starts below the last one

        # Start filling in the table below
        screen.addPanel(
            self.getNextWidgetName(),
            "",
            "",
            False,
            False,
            self.X_AREA - 8,
            self.Y_AREA_VC - 15,  # HHG: was self.Y_AREA - 15
            self.W_AREA + 20,
            self.H_AREA_VC + 22,  # HHG: was self.H_AREA + 22
            PanelStyles.PANEL_STYLE_BLUE50,
        )
        szTable = self.getNextWidgetName()
        screen.addTableControlGFC(
            szTable,
            6,
            self.X_AREA,
            self.Y_AREA_VC,  # HHG: was self.Y_AREA
            self.W_AREA,
            self.H_AREA_VC,  # HHG: was self.H_AREA
            False,
            False,
            32,
            32,
            TableStyles.TABLE_STYLE_STANDARD,
        )
        screen.setTableColumnHeader(szTable, 0, "", self.TABLE_WIDTH_0)
        screen.setTableColumnHeader(szTable, 1, "", self.TABLE_WIDTH_1)
        screen.setTableColumnHeader(szTable, 2, "", self.TABLE_WIDTH_2)
        screen.setTableColumnHeader(szTable, 3, "", self.TABLE_WIDTH_3)
        screen.setTableColumnHeader(szTable, 4, "", self.TABLE_WIDTH_4)
        screen.setTableColumnHeader(szTable, 5, "", self.TABLE_WIDTH_5)
        screen.appendTableRow(szTable)

        for iLoopVC in range(gc.getNumVictoryInfos()):
            victory = gc.getVictoryInfo(iLoopVC)
            if (
                gc.getGame().isVictoryValid(iLoopVC) and (iLoopVC != 7) and (iLoopVC != 6)
            ):  # 3Miro: Changes to the Victory screen

                iNumRows = screen.getTableNumRows(szTable)

                szVictoryType = u"<font=4b>" + victory.getDescription().upper() + u"</font>"
                if victory.isEndScore() and (
                    gc.getGame().getMaxTurns() > gc.getGame().getElapsedGameTurns()
                ):
                    szVictoryType += (
                        "    ("
                        + text(
                            "TXT_KEY_MISC_TURNS_LEFT",
                            gc.getGame().getMaxTurns() - gc.getGame().getElapsedGameTurns(),
                        )
                        + ")"
                    )

                iVictoryTitleRow = iNumRows - 1
                screen.setTableText(
                    szTable,
                    0,
                    iVictoryTitleRow,
                    szVictoryType,
                    "",
                    WidgetTypes.WIDGET_GENERAL,
                    -1,
                    -1,
                    CvUtil.FONT_LEFT_JUSTIFY,
                )

                bSpaceshipFound = False
                bEntriesFound = False

                if victory.isTargetScore() and gc.getGame().getTargetScore() != 0:

                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text("TXT_KEY_VICTORY_SCREEN_TARGET_SCORE", gc.getGame().getTargetScore()),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - start
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        activePlayer.getCivilizationShortDescription() + ":",
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - end
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        (u"%d" % ourScore),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

                    if iBestScoreTeam != -1:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getPlayer(iBestScoreTeam).getCivilizationShortDescription(0) + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            (u"%d" % bestScore),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )

                    bEntriesFound = True

                if victory.isEndScore():

                    szText1 = text(
                        "TXT_KEY_VICTORY_SCREEN_HIGHEST_SCORE",
                        CyGameTextMgr().getTimeStr(
                            gc.getGame().getStartTurn() + gc.getGame().getMaxTurns(), False
                        ),
                    )

                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        szText1,
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - start
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        activePlayer.getCivilizationShortDescription() + ":",
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - end
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        (u"%d" % ourScore),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

                    if iBestScoreTeam != -1:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getPlayer(iBestScoreTeam).getCivilizationShortDescription(0) + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            (u"%d" % bestScore),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )

                    bEntriesFound = True

                if victory.isConquest() and iLoopVC != 7:  # Rhye
                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text("TXT_KEY_VICTORY_SCREEN_ELIMINATE_ALL"),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        text("TXT_KEY_VICTORY_SCREEN_RIVALS_LEFT"),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        unicode(nRivals),  # type: ignore
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    bEntriesFound = True

                if gc.getGame().getAdjustedPopulationPercent(iLoopVC) > 0:
                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text(
                            "TXT_KEY_VICTORY_SCREEN_PERCENT_POP",
                            gc.getGame().getAdjustedPopulationPercent(iLoopVC),
                        ),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - start
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        activePlayer.getCivilizationShortDescription() + ":",
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - end
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        (u"%.2f%%" % popPercent),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    if iBestPopTeam != -1:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getPlayer(iBestPopTeam).getCivilizationShortDescription(0) + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            (u"%.2f%%" % (bestPop * 100 / totalPop)),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    bEntriesFound = True

                if gc.getGame().getAdjustedLandPercent(iLoopVC) > 0:
                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text(
                            "TXT_KEY_VICTORY_SCREEN_PERCENT_LAND",
                            gc.getGame().getAdjustedLandPercent(iLoopVC),
                        ),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - start
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        activePlayer.getCivilizationShortDescription() + ":",
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - end
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        (u"%.2f%%" % landPercent),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    if iBestLandTeam != -1:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getPlayer(iBestLandTeam).getCivilizationShortDescription(0) + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            (u"%.2f%%" % (bestLand * 100 / totalLand)),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    bEntriesFound = True

                if victory.getReligionPercent() > 0:
                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text(
                            "TXT_KEY_VICTORY_SCREEN_PERCENT_RELIGION", victory.getReligionPercent()
                        ),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    if iOurReligion != -1:
                        screen.setTableText(
                            szTable,
                            2,
                            iRow,
                            gc.getReligionInfo(iOurReligion).getDescription() + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        screen.setTableText(
                            szTable,
                            3,
                            iRow,
                            (u"%d%%" % ourReligionPercent),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    else:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            2,
                            iRow,
                            activePlayer.getCivilizationShortDescription() + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            3,
                            iRow,
                            u"No Holy City",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    if iBestReligion != -1:
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getReligionInfo(iBestReligion).getDescription() + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            (u"%d%%" % religionPercent),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    bEntriesFound = True

                if victory.getTotalCultureRatio() > 0:
                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text(
                            "TXT_KEY_VICTORY_SCREEN_PERCENT_CULTURE",
                            int((100.0 * bestCulture) / victory.getTotalCultureRatio()),
                        ),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - start
                    screen.setTableText(
                        szTable,
                        2,
                        iRow,
                        activePlayer.getCivilizationShortDescription() + ":",
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    # Rhye - end
                    screen.setTableText(
                        szTable,
                        3,
                        iRow,
                        unicode(ourCulture),  # type: ignore
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )
                    if iBestLandTeam != -1:
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            4,
                            iRow,
                            gc.getPlayer(iBestCultureTeam).getCivilizationShortDescription(0)
                            + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            5,
                            iRow,
                            unicode(bestCulture),  # type: ignore
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                    bEntriesFound = True

                iBestBuildingTeam = -1
                bestBuilding = 0
                for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
                    if (
                        gc.getTeam(iLoopTeam).isAlive()
                        and not gc.getTeam(iLoopTeam).isMinorCiv()
                        and not gc.getTeam(iLoopTeam).isBarbarian()
                    ):
                        if iLoopTeam != iActiveTeam and (
                            activePlayer.getTeam().isHasMet(iLoopTeam)
                            or gc.getGame().isDebugMode()
                        ):
                            teamBuilding = 0
                            for i in range(gc.getNumBuildingClassInfos()):
                                if gc.getBuildingClassInfo(i).getVictoryThreshold(iLoopVC) > 0:
                                    teamBuilding += gc.getTeam(iLoopTeam).getBuildingClassCount(i)
                            if teamBuilding > bestBuilding:
                                bestBuilding = teamBuilding
                                iBestBuildingTeam = iLoopTeam

                for i in range(gc.getNumBuildingClassInfos()):
                    if gc.getBuildingClassInfo(i).getVictoryThreshold(iLoopVC) > 0:
                        iRow = screen.appendTableRow(szTable)
                        szNumber = unicode(gc.getBuildingClassInfo(i).getVictoryThreshold(iLoopVC))  # type: ignore
                        screen.setTableText(
                            szTable,
                            0,
                            iRow,
                            text(
                                "TXT_KEY_VICTORY_SCREEN_BUILDING",
                                szNumber,
                                gc.getBuildingClassInfo(i).getTextKey(),
                            ),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            2,
                            iRow,
                            activePlayer.getCivilizationShortDescription() + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            3,
                            iRow,
                            activePlayer.getTeam().getBuildingClassCount(i),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        if iBestBuildingTeam != -1:
                            # Rhye - start
                            screen.setTableText(
                                szTable,
                                4,
                                iRow,
                                gc.getPlayer(iBestBuildingTeam).getCivilizationShortDescription(0)
                                + ":",
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            # Rhye - end
                            screen.setTableText(
                                szTable,
                                5,
                                iRow,
                                gc.getTeam(iBestBuildingTeam).getBuildingClassCount(i),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        bEntriesFound = True

                iBestProjectTeam = -1
                bestProject = 0
                for iLoopTeam in range(gc.getMAX_CIV_TEAMS()):
                    if (
                        gc.getTeam(iLoopTeam).isAlive()
                        and not gc.getTeam(iLoopTeam).isMinorCiv()
                        and not gc.getTeam(iLoopTeam).isBarbarian()
                    ):
                        if iLoopTeam != iActiveTeam and (
                            activePlayer.getTeam().isHasMet(iLoopTeam)
                            or gc.getGame().isDebugMode()
                        ):
                            teamProject = 0
                            for i in range(gc.getNumProjectInfos()):
                                if gc.getProjectInfo(i).getVictoryThreshold(iLoopVC) > 0:
                                    teamProject += gc.getTeam(iLoopTeam).getProjectCount(i)
                            if teamProject > bestProject:
                                bestProject = teamProject
                                iBestProjectTeam = iLoopTeam

                for i in range(gc.getNumProjectInfos()):
                    if gc.getProjectInfo(i).getVictoryThreshold(iLoopVC) > 0:
                        iRow = screen.appendTableRow(szTable)
                        if gc.getProjectInfo(i).getVictoryMinThreshold(
                            iLoopVC
                        ) == gc.getProjectInfo(i).getVictoryThreshold(iLoopVC):
                            szNumber = unicode(gc.getProjectInfo(i).getVictoryThreshold(iLoopVC))  # type: ignore
                        else:
                            szNumber = (
                                unicode(gc.getProjectInfo(i).getVictoryMinThreshold(iLoopVC))  # type: ignore
                                + u"-"
                                + unicode(gc.getProjectInfo(i).getVictoryThreshold(iLoopVC))  # type: ignore
                            )
                        screen.setTableText(
                            szTable,
                            0,
                            iRow,
                            text(
                                "TXT_KEY_VICTORY_SCREEN_BUILDING",
                                szNumber,
                                gc.getProjectInfo(i).getTextKey(),
                            ),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - start
                        screen.setTableText(
                            szTable,
                            2,
                            iRow,
                            activePlayer.getCivilizationShortDescription() + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        # Rhye - end
                        screen.setTableText(
                            szTable,
                            3,
                            iRow,
                            str(activePlayer.getTeam().getProjectCount(i)),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )

                        # check if spaceship
                        # if (gc.getProjectInfo(i).isSpaceship() and (activePlayer.getTeam().getProjectCount(i) > 0)):
                        if gc.getProjectInfo(i).isSpaceship():
                            bSpaceshipFound = True

                        if iBestProjectTeam != -1:
                            # Rhye - start
                            screen.setTableText(
                                szTable,
                                4,
                                iRow,
                                gc.getPlayer(iBestProjectTeam).getCivilizationShortDescription(0)
                                + ":",
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            # Rhye - end
                            screen.setTableText(
                                szTable,
                                5,
                                iRow,
                                unicode(gc.getTeam(iBestProjectTeam).getProjectCount(i)),  # type: ignore
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        bEntriesFound = True

                # add spaceship button
                if bSpaceshipFound:
                    screen.setButtonGFC(
                        "SpaceShipButton" + str(iLoopVC),
                        text("TXT_KEY_GLOBELAYER_STRATEGY_VIEW"),
                        "",
                        0,
                        0,
                        15,
                        10,
                        WidgetTypes.WIDGET_GENERAL,
                        self.SPACESHIP_SCREEN_BUTTON,
                        -1,
                        ButtonStyles.BUTTON_STYLE_STANDARD,
                    )
                    screen.attachControlToTableCell(
                        "SpaceShipButton" + str(iLoopVC), szTable, iVictoryTitleRow, 1
                    )

                    victoryDelay = gc.getTeam(iActiveTeam).getVictoryCountdown(iLoopVC)
                    if (victoryDelay > 0) and (
                        gc.getGame().getGameState() != GameStateTypes.GAMESTATE_EXTENDED
                    ):
                        victoryDate = CyGameTextMgr().getTimeStr(turn() + victoryDelay, False)
                        screen.setTableText(
                            szTable,
                            2,
                            iVictoryTitleRow,
                            text("TXT_KEY_SPACE_SHIP_SCREEN_ARRIVAL") + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        screen.setTableText(
                            szTable,
                            3,
                            iVictoryTitleRow,
                            victoryDate,
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        screen.setTableText(
                            szTable,
                            4,
                            iVictoryTitleRow,
                            text("TXT_KEY_REPLAY_SCREEN_TURNS") + ":",
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        screen.setTableText(
                            szTable,
                            5,
                            iVictoryTitleRow,
                            str(victoryDelay),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )

                if victory.isDiploVote():
                    for (iVoteBuildingClass, iUNTeam, bUnknown) in aiVoteBuildingClass:
                        iRow = screen.appendTableRow(szTable)
                        screen.setTableText(
                            szTable,
                            0,
                            iRow,
                            text(
                                "TXT_KEY_VICTORY_SCREEN_ELECTION",
                                gc.getBuildingClassInfo(iVoteBuildingClass).getTextKey(),
                            ),
                            "",
                            WidgetTypes.WIDGET_GENERAL,
                            -1,
                            -1,
                            CvUtil.FONT_LEFT_JUSTIFY,
                        )
                        if iUNTeam != -1:
                            if bUnknown:
                                szName = text("TXT_KEY_TOPCIVS_UNKNOWN")
                            else:
                                # Rhye - start
                                szName = gc.getPlayer(iUNTeam).getCivilizationShortDescription(0)
                                # Rhye - end
                            screen.setTableText(
                                szTable,
                                2,
                                iRow,
                                text("TXT_KEY_VICTORY_SCREEN_BUILT", szName),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        else:
                            screen.setTableText(
                                szTable,
                                2,
                                iRow,
                                text("TXT_KEY_VICTORY_SCREEN_NOT_BUILT"),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        bEntriesFound = True

                if (
                    victory.getCityCulture() != CultureLevelTypes.NO_CULTURELEVEL
                    and victory.getNumCultureCities() > 0
                ):
                    ourBestCities = self.getListCultureCities(self.iActivePlayer)[
                        0 : victory.getNumCultureCities()
                    ]

                    iBestCulturePlayer = -1
                    bestCityCulture = 0
                    maxCityCulture = gc.getCultureLevelInfo(
                        victory.getCityCulture()
                    ).getSpeedThreshold(gc.getGame().getGameSpeedType())
                    for iLoopPlayer in range(gc.getMAX_PLAYERS()):
                        if (
                            gc.getPlayer(iLoopPlayer).isAlive()
                            and not gc.getPlayer(iLoopPlayer).isMinorCiv()
                            and not gc.getPlayer(iLoopPlayer).isBarbarian()
                        ):
                            if iLoopPlayer != self.iActivePlayer and (
                                activePlayer.getTeam().isHasMet(
                                    gc.getPlayer(iLoopPlayer).getTeam()
                                )
                                or gc.getGame().isDebugMode()
                            ):
                                theirBestCities = self.getListCultureCities(iLoopPlayer)[
                                    0 : victory.getNumCultureCities()
                                ]

                                iTotalCulture = 0
                                for loopCity in theirBestCities:
                                    if loopCity[0] >= maxCityCulture:
                                        iTotalCulture += maxCityCulture
                                    else:
                                        iTotalCulture += loopCity[0]

                                if iTotalCulture >= bestCityCulture:
                                    bestCityCulture = iTotalCulture
                                    iBestCulturePlayer = iLoopPlayer

                    if iBestCulturePlayer != -1:
                        theirBestCities = self.getListCultureCities(iBestCulturePlayer)[
                            0 : (victory.getNumCultureCities())
                        ]
                    else:
                        theirBestCities = []

                    iRow = screen.appendTableRow(szTable)
                    screen.setTableText(
                        szTable,
                        0,
                        iRow,
                        text(
                            "TXT_KEY_VICTORY_SCREEN_CITY_CULTURE",
                            victory.getNumCultureCities(),
                            gc.getCultureLevelInfo(victory.getCityCulture()).getTextKey(),
                        ),
                        "",
                        WidgetTypes.WIDGET_GENERAL,
                        -1,
                        -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

                    for i in range(victory.getNumCultureCities()):
                        if len(ourBestCities) > i:
                            screen.setTableText(
                                szTable,
                                2,
                                iRow,
                                ourBestCities[i][1].getName() + ":",
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            screen.setTableText(
                                szTable,
                                3,
                                iRow,
                                str(ourBestCities[i][0]),
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        if len(theirBestCities) > i:
                            screen.setTableText(
                                szTable,
                                4,
                                iRow,
                                theirBestCities[i][1].getName() + ":",
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                            screen.setTableText(
                                szTable,
                                5,
                                iRow,
                                unicode(theirBestCities[i][0]),  # type: ignore
                                "",
                                WidgetTypes.WIDGET_GENERAL,
                                -1,
                                -1,
                                CvUtil.FONT_LEFT_JUSTIFY,
                            )
                        if i < victory.getNumCultureCities() - 1:
                            iRow = screen.appendTableRow(szTable)
                    bEntriesFound = True

                # Rhye - start # 3Miro: this should never get called
                # if (iLoopVC == 7):
                # for i in range(3):
                # iRow = screen.appendTableRow(szTable)
                # screen.setTableText(szTable, 0, iRow, text(tGoals[self.iActivePlayer][i]), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
                # screen.setTableText(szTable, 2, iRow, text("TXT_KEY_VICTORY_SCREEN_ACCOMPLISHED"), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
                # if (getGoal(self.iActivePlayer, i) == 1):
                # screen.setTableText(szTable, 3, iRow, text("TXT_KEY_VICTORY_SCREEN_YES"), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
                # elif (getGoal(self.iActivePlayer, i) == 0):
                # screen.setTableText(szTable, 3, iRow, text("TXT_KEY_VICTORY_SCREEN_NO"), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
                # else:
                # screen.setTableText(szTable, 3, iRow, text("TXT_KEY_VICTORY_SCREEN_NOTYET"), "", WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY)
                # bEntriesFound = True
                # Rhye - end

                if bEntriesFound and (iLoopVC < 4):  # 3Miro: last one appends 2 rows
                    screen.appendTableRow(szTable)
                    screen.appendTableRow(szTable)

        self.drawCleanerVictoryConditions()

        # civ picker dropdown
        if CyGame().isDebugMode():
            self.szDropdownName = self.DEBUG_DROPDOWN_ID
            screen.addDropDownBoxGFC(
                self.szDropdownName,
                22,
                12,
                300,
                WidgetTypes.WIDGET_GENERAL,
                -1,
                -1,
                FontTypes.GAME_FONT,
            )
            for j in range(gc.getMAX_PLAYERS()):
                if gc.getPlayer(j).isAlive():
                    screen.addPullDownString(
                        self.szDropdownName,
                        gc.getPlayer(j).getCivilizationShortDescription(0),
                        j,
                        j,
                        False,
                    )

        self.drawTabs()

    def getListCultureCities(self, iPlayer):
        if iPlayer >= 0:
            player = PyPlayer(iPlayer)
            if player.isAlive():
                cityList = player.getCityList()
                listCultureCities = len(cityList) * [(0, 0)]
                i = 0
                for city in cityList:
                    listCultureCities[i] = (city.getCulture(), city)
                    i += 1
                listCultureCities.sort()
                listCultureCities.reverse()
                return listCultureCities
        return []

    # returns a unique ID for a widget in this screen
    def getNextWidgetName(self):
        szName = self.WIDGET_ID + str(self.nWidgetCount)
        self.nWidgetCount += 1
        return szName

    def deleteAllWidgets(self):
        screen = self.getScreen()
        i = self.nWidgetCount - 1
        while i >= 0:
            self.nWidgetCount = i
            screen.deleteWidget(self.getNextWidgetName())
            i -= 1

        self.nWidgetCount = 0
        for iGoal in range(3):  # HHG: the named map links of the goal panels
            screen.deleteWidget("UHVMapLink%d" % iGoal)

    # handle the input for this screen...
    # HHG: a goal city clicked (icon, 3D view, table cell): F10 closes; an own city opens its city screen (closing it
    # returns to the map, as the other screens do - user 2026-12-17), a foreign city centres the map
    def jumpToCity(self, iIndex):
        x, y = self.lCityJumps[iIndex]
        self.getScreen().hideScreen()
        pPlot = CyMap().plot(x, y)
        if pPlot.isCity() and pPlot.getPlotCity().getOwner() == self.iActivePlayer:
            CyInterface().selectCity(pPlot.getPlotCity(), True)  # CyCity
        else:
            CyCamera().JustLookAtPlot(pPlot)
        return 1

    def handleInput(self, inputClass):
        if inputClass.getNotifyCode() == NotifyCode.NOTIFY_LISTBOX_ITEM_SELECTED:
            # HHG: a cell of a goal city table (the table reports a selection, not a click)
            if inputClass.getData1() == CITY_JUMP and 0 <= inputClass.getData2() < len(self.lCityJumps):
                return self.jumpToCity(inputClass.getData2())
            if inputClass.getFunctionName() == self.DEBUG_DROPDOWN_ID:
                szName = self.DEBUG_DROPDOWN_ID
                iIndex = self.getScreen().getSelectedPullDownID(szName)
                self.iActivePlayer = self.getScreen().getPullDownData(szName, iIndex)
                self.iScreen = VICTORY_CONDITION_SCREEN
                self.showVictoryConditionScreen()
        elif inputClass.getNotifyCode() == NotifyCode.NOTIFY_CLICKED:
            # HHG: goal city icon or 3D view
            if inputClass.getData1() == CITY_JUMP and 0 <= inputClass.getData2() < len(self.lCityJumps):
                return self.jumpToCity(inputClass.getData2())
            # HHG: a province name (user 2026-12-11): close the screen and centre the map on the province
            if inputClass.getData1() == PROVINCE_JUMP:
                iProv = inputClass.getData2()
                pPlot = self.getProvinceCentre(iProv)
                if pPlot is not None:
                    self.getScreen().hideScreen()
                    CyCamera().JustLookAtPlot(pPlot)
                    # (user 2026-12-11) the province coloured in its goal state colour; removed when F10 opens again
                    # or at the next turn start
                    szColor = "COLOR_YELLOW"
                    for dGoal in self.dExtras.values():
                        for iLoop, szLoop in dGoal["provinces"]:
                            if iLoop == iProv:
                                szColor = szLoop
                    Victory.showGoalOverlay([(iProv, szColor)], [])
                return 1
            # HHG: "show on map" of a goal: close the screen and colour the goal's provinces / plots on the map
            if inputClass.getFunctionName() == "UHVMapLink" and self.dExtras.has_key(inputClass.getID()):
                dExtras = self.dExtras[inputClass.getID()]
                self.getScreen().hideScreen()
                Victory.showGoalOverlay(dExtras["provinces"], dExtras["plots"])
                return 1
            if inputClass.getFunctionName() == self.VC_TAB_ID:
                self.iScreen = VICTORY_CONDITION_SCREEN
                self.showVictoryConditionScreen()
            elif inputClass.getFunctionName() == self.SETTINGS_TAB_ID:
                self.iScreen = GAME_SETTINGS_SCREEN
                self.showGameSettingsScreen()
            elif inputClass.getFunctionName() == self.UN_RESOLUTION_TAB_ID:
                self.iScreen = UN_RESOLUTION_SCREEN
                self.showVotingScreen()
            elif inputClass.getFunctionName() == self.UN_MEMBERS_TAB_ID:
                self.iScreen = UN_MEMBERS_SCREEN
                self.showMembersScreen()
            elif inputClass.getFunctionName() == self.COLONY_TAB_ID:
                self.iScreen = COLONY_SCREEN
                self.showColoniesScreen()
            elif inputClass.getData1() == self.SPACESHIP_SCREEN_BUTTON:
                # close screen
                screen = self.getScreen()
                screen.setDying(True)
                CyInterface().clearSelectedCities()

                # popup spaceship screen
                popupInfo = CyPopupInfo()
                popupInfo.setButtonPopupType(ButtonPopupTypes.BUTTONPOPUP_PYTHON_SCREEN)
                popupInfo.setData1(-1)
                popupInfo.setText(u"showSpaceShip")
                popupInfo.addPopup(self.iActivePlayer)

    def update(self, fDelta):
        return

    def getCivHelpsTexts(self):
        # HHG: only the active civ's function is called (was: all 28 built every time); it also fills self.dExtras
        self.resetExtras()
        dCivs = {
            Civ.BYZANTIUM: self.getByzantiumText,
            Civ.FRANCE: self.getFrankiaText,
            Civ.ARABIA: self.getArabiaText,
            Civ.BULGARIA: self.getBulgariaText,
            Civ.CORDOBA: self.getCordobaText,
            Civ.VENECIA: self.getVeneciaText,
            Civ.BURGUNDY: self.getBurgundyText,
            Civ.GERMANY: self.getGermanyText,
            Civ.NOVGOROD: self.getNovgorodText,
            Civ.NORWAY: self.getNorwayText,
            Civ.KIEV: self.getKievText,
            Civ.HUNGARY: self.getHungaryText,
            Civ.CASTILE: self.getSpainText,
            Civ.DENMARK: self.getDenmarkText,
            Civ.SCOTLAND: self.getScotlandText,
            Civ.POLAND: self.getPolandText,
            Civ.GENOA: self.getGenoaText,
            Civ.MOROCCO: self.getMoroccoText,
            Civ.ENGLAND: self.getEnglandText,
            Civ.PORTUGAL: self.getPortugalText,
            Civ.ARAGON: self.getAragonText,
            Civ.SWEDEN: self.getSwedenText,
            Civ.PRUSSIA: self.getPrussiaText,
            Civ.LITHUANIA: self.getLithuaniaText,
            Civ.AUSTRIA: self.getAustriaText,
            Civ.OTTOMAN: self.getTurkeyText,
            Civ.MOSCOW: self.getMoscowText,
            Civ.DUTCH: self.getDutchText,
        }
        try:
            return dCivs[self.iActivePlayer]()
        except:
            # a display error must not break the screen: the goal panels then show their goal text only
            traceback.print_exc()
            self.resetExtras()
            return self.getEmptyTexts()

    # HHG - start: "lose no city" goals (POR2, BUL3): "No cities lost", plus how many own cities a visible enemy combat
    # unit stands within 2 tiles of (only what the player can see; lEnemies = the players whose conquests count, None = any
    # enemy at war incl. the barbarians)
    def getNoCitiesLostLine(self, lEnemies=None):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        iTeam = pPlayer.getTeam()
        pTeam = gc.getTeam(iTeam)
        iThreat = 0
        (loopCity, it) = pPlayer.firstCity(False)
        while loopCity:
            if self.isCityThreatened(loopCity, iTeam, pTeam, lEnemies):
                iThreat += 1
            (loopCity, it) = pPlayer.nextCity(it, False)
        sLine = text("TXT_KEY_UHV_NO_CITIES_LOST")
        if iThreat == 1:
            sLine += text("TXT_KEY_UHV_CITIES_UNDER_THREAT_ONE")
        elif iThreat > 1:
            sLine += text("TXT_KEY_UHV_CITIES_UNDER_THREAT", iThreat)
        return sLine

    def isCityThreatened(self, city, iTeam, pTeam, lEnemies):
        iX = city.getX()
        iY = city.getY()
        for iDX in range(-2, 3):
            for iDY in range(-2, 3):
                pPlot = gc.getMap().plot(iX + iDX, iY + iDY)
                if pPlot.isNone() or not pPlot.isVisible(iTeam, False):
                    continue
                for i in range(pPlot.getNumUnits()):
                    pUnit = pPlot.getUnit(i)
                    if pUnit.baseCombatStr() <= 0 or pUnit.isInvisible(iTeam, False):
                        continue
                    iOwner = pUnit.getOwner()
                    if lEnemies is not None and iOwner not in lEnemies:
                        continue
                    if iOwner == Civ.BARBARIAN or pTeam.isAtWar(gc.getPlayer(iOwner).getTeam()):
                        return True
        return False

    # HHG - end

    def getHelpLine(self, sKey):
        return u"<font=2><color=142,148,124>" + text(sKey) + u"</color></font>\n"  # HHG: small font for the grey help line

    def getBarCityCulture(self, city):
        return city.getCulture(city.getOwner())

    def getByzantiumText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 6 cities in the listed provinces (1200AD start: a golden age by 1347 - Great People of different types)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            pPlayer = gc.getPlayer(iPlayer)
            # the Great People symbol as the bar's label (user 2026-12-12: any kind counts)
            self.addBar(
                0, pPlayer.unitsGoldenAgeReady(), pPlayer.unitsRequiredForGoldenAge(), u"", None, self.measureIcon("greatpeople")
            )
        else:
            sText1 += self.getCityProvinceString(Victory.tByzantiumControl, 0, 6)
        # UHV2
        sText2 += self.getProvinceString(Victory.getByzantiumControlII(), 1)  # HHG: 1200AD list where it applies
        # UHV3: Constantinople largest and most cultured city, richest civ
        # HHG (goal kind 7): 3D view of the city, one ranking line per measure (own capital: no owner line)
        tConstantinople = civilization(iPlayer).location.capital
        self.setCityView(2, tConstantinople)
        sText3 += self.getCityRankingString(text("TXT_KEY_UHV_RANK_SIZE"), tConstantinople, lambda city: city.getPopulation())
        sText3 += "\n" + self.getCityRankingString(
            text("TXT_KEY_UHV_RANK_CULTURE"), tConstantinople, self.getBarCityCulture, self.measureIcon("culture")
        )
        sText3 += "\n" + self.getCivRankingString(
            text("TXT_KEY_UHV_GOLD"), lambda i: gc.getPlayer(i).getGold(), None, None, self.measureIcon("gold")
        )
        return [sText1, sText2, sText3]

    def getFrankiaText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1 (1200AD start: The Hundred Years' War)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText1 += self.getProvinceString(Victory.tFranceControl1200AD, 0)
        else:
            sText1 += self.getProvinceString(Victory.tFrankControl, 0)
        # UHV2
        tPlot = CITIES[City.JERUSALEM]
        self.setCityView(1, tPlot)  # HHG: goal kind 6
        sText2 += self.getOwnerLine(tPlot)
        # UHV3: 5 colonies
        self.addColonySlots(2, 5)
        return [sText1, sText2, sText3]

    def getArabiaText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1 (1200AD start: The Jihad - 25 units of Christian civilizations destroyed)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addBar(0, gc.getPlayer(self.iActivePlayer).getUHVCounter(0), 25, text("TXT_KEY_UHV_BAR_UNITS_DESTROYED"))
        else:
            sText1 += self.getProvinceString(Victory.tArabiaControlI, 0)
        # UHV2: provinces + most advanced civilization
        sText2 += self.getProvinceString(Victory.tArabiaControlII, 1)
        sText2 += "\n" + self.getCivRankingString(text("TXT_KEY_UHV_RANK_TECHS"), self.getNumTechs, civilizations().main().ids())
        # UHV3: Islam in 35% of Europe's population
        dShares = {}
        for iReligion in range(gc.getNumReligionInfos()):
            dShares[iReligion] = gc.getGame().calculateReligionPercent(iReligion)
        self.addShareBar(2, dShares, Religion.ISLAM, text("TXT_KEY_UHV_SEG_POPULATION", u"").strip(), u" / 35%")  # HHG
        return [sText1, sText2, sText3]

    def getNumTechs(self, iCiv):
        pTeam = gc.getTeam(gc.getPlayer(iCiv).getTeam())
        iCount = 0
        for iTech in range(gc.getNumTechInfos()):
            if pTeam.isHasTech(iTech):
                iCount += 1
        return iCount

    def getBulgariaText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1 (1200AD start: Lord of Thrace - Thrace by 1304)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText1 += self.getProvinceString(Victory.tBulgariaControl1200AD, 0)
        else:
            sText1 += self.getProvinceString(Victory.tBulgariaControl, 0)
        # UHV2: 100 Orthodox faith points (1200AD start: The Tarnovo School - Tarnovo + the cathedral icon)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addCityButton(1, Victory.tTarnovo)
            iHave = 0
            if Victory.hasTarnovoCathedral():
                iHave = 1
            self.addBuildingSlots(1, Building.ORTHODOX_CATHEDRAL, 1, iHave)
        else:
            self.addBar(1, pPlayer.getFaith(), Victory.getBulgariaFaithTarget(), u"", None, self.measureIcon("faith"))
        # UHV3: lose no city
        sText3 = self.getHelpLine("TXT_KEY_UHV_BUL3_HELP") + self.getNoCitiesLostLine(
            [Civ.BARBARIAN, Civ.BYZANTIUM, Civ.OTTOMAN]
        )  # HHG: + the status line (losses to the barbarians, incl. the Mongols, Byzantium and the Ottomans count)
        return [sText1, sText2, sText3]

    def getCordobaText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: Cordoba the largest city
        tCordoba = civilization(iPlayer).location.capital
        self.setCityView(0, tCordoba)  # HHG: goal kind 7
        sText1 += self.getCityRankingString(text("TXT_KEY_UHV_RANK_SIZE"), tCordoba, lambda city: city.getPopulation())
        # UHV2: three named wonders
        for iWonder in Victory.tCordobaWonders:
            self.addBuildingSlots(1, iWonder, 1)
        # UHV3
        sText3 += self.addReligionCityTable(2, Victory.tCordobaIslamize, Religion.ISLAM, False)  # HHG: goal kind 5
        return [sText1, sText2, sText3]

    def getVeneciaText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1 (1200AD start: The Return to Dalmatia - Dalmatia by 1420)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText1 += self.getProvinceString(Victory.tVenetianControl1200AD, 0)
        else:
            sText1 += self.getProvinceString(Victory.tVenetianControl, 0)
        # UHV2: Constantinople + provinces (1200AD start: only Morea and Crete by 1261)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText2 += self.getProvinceString(Victory.tVenetianControlII1200AD, 1)
        else:
            tConstantinople = civilization(Civ.BYZANTIUM).location.capital
            sText2 += self.checkCity(tConstantinople, iPlayer, text("TXT_KEY_CITY_NAME_CONSTANTINOPLE"), True)
            self.addCityButton(1, tConstantinople)
            sText2 += "\n" + self.getProvinceString(Victory.tVenetianControlII, 1)
        # UHV3 (goal kind 12): Atlantic Access >> the colonies (Vinland is Norway's)
        self.addColonyChain(2)
        return [sText1, sText2, sText3]

    def getBurgundyText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 12000 culture
        self.addBar(0, pPlayer.getUHVCounter(0), 12000, u"", pPlayer.countCultureProduced(), self.measureIcon("culture"))
        # UHV2
        sText2 += self.getProvinceString(Victory.tBurgundyControl, 1)
        # UHV3: higher score than France, England and the Holy Roman Empire
        lCivs = [self.iActivePlayer] + list(Victory.tBurgundyOutrank)
        sText3 += self.getGroupRankingString(text("TXT_KEY_UHV_RANK_SCORE"), self.getScore, lCivs)  # HHG
        return [sText1, sText2, sText3]

    def getScore(self, iCiv):
        return gc.getGame().getPlayerScore(iCiv)

    def getGermanyText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1 (1200AD start: The Imperial Diet - the wonder, or its missing tech, as one icon)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addBuildingSlots(0, Wonder.IMPERIAL_DIET, 1)
        else:
            sText1 += self.getProvinceString(Victory.tGermanyControl, 0)
        # UHV2: found Protestantism - chain of icons: Catholic state religion >> Printing Press >> Protestantism (HHG)
        # HHG: no hint (user 2026-12-11: the icon chain shows the rule)
        self.addChain(
            1,
            [
                self.getReligionChainEntry(Religion.CATHOLICISM, False),
                self.getTechChainEntry(Technology.PRINTING_PRESS),
                self.getReligionChainEntry(Religion.PROTESTANTISM, True),
            ],
        )
        self.dExtras[1]["rowlabel"] = text("TXT_KEY_CIVIC_STATE_RELIGION") + u":"  # HHG: "Staatsreligion:" before the chain
        # UHV3
        sText3 += self.getProvinceString(Victory.tGermanyControlII, 2)
        return [sText1, sText2, sText3]

    def getNovgorodText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tNovgorodControl, 0)
        # UHV2: 11 furs inside the borders (traded furs do not count)
        sText2 = self.getHelpLine("TXT_KEY_UHV_NOV2_HELP")
        iNumFurs = pPlayer.countCultBorderBonuses(Bonus.FUR)
        self.addCountSlots(
            1, gc.getBonusInfo(Bonus.FUR).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, Bonus.FUR, iNumFurs, 11
        )
        iMyTeam = pPlayer.getTeam()
        for pPlot in plots.all().entities():
            if pPlot.getBonusType(iMyTeam) == Bonus.FUR:
                if pPlot.getOwner() == self.iActivePlayer:
                    self.dExtras[1]["plots"].append((pPlot.getX(), pPlot.getY(), "COLOR_GREEN"))
                elif pPlot.isRevealed(iMyTeam, False):
                    self.dExtras[1]["plots"].append((pPlot.getX(), pPlot.getY(), "COLOR_RED"))
        # UHV3: the province of Moscow or Muscovy as vassal - Muscovy as civ target (13b), the province as a clickable
        # province list (user 2026-12-11: single provinces clickable too)
        self.addCivTargets(2, [Civ.MOSCOW])
        sText3 += self.getProvinceString((Province.MOSCOW,), 2)
        return [sText1, sText2, sText3]

    def getNorwayText(self):
        iPlayer = self.iActivePlayer
        pPlayer = gc.getPlayer(iPlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 100 Viking points and Vinland (1200AD start: The Old Covenant - Iceland by 1262)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText1 += self.getProvinceString(Victory.tNorwayControl1200AD, 0)
        else:
            sText1 = self.getHelpLine("TXT_KEY_UHV_NOR1_HELP")
            self.addBar(0, pPlayer.getUHVCounter(0), 100, text("TXT_KEY_UHV_BAR_VIKING"))
            self.addProjectButton(0, Colony.VINLAND)
        # UHV2 (1200AD start: The Double Kingdom - Sweden as vassal, no deadline: green vassal, red independent, grey unborn)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addCivTargets(1, [Civ.SWEDEN])  # HHG: goal kind 13b
        else:
            sText2 += self.getProvinceString(Victory.tNorwayControl, 1)
        # UHV3: higher score than the listed civs
        lCivs = [iPlayer] + list(Victory.tNorwayOutrank)
        sText3 += self.getGroupRankingString(text("TXT_KEY_UHV_RANK_SCORE"), self.getScore, lCivs)  # HHG
        return [sText1, sText2, sText3]

    def getKievText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 2 Orthodox cathedrals, 8 Orthodox monasteries (1200AD start: 2 Great Theologians settled in Kyiv)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addCityButton(0, civilization(Civ.KIEV).location.capital)
            self.addCountSlots(
                0,
                gc.getSpecialistInfo(Specialist.GREAT_PROPHET).getButton(),
                WidgetTypes.WIDGET_PEDIA_JUMP_TO_SPECIALIST,
                Specialist.GREAT_PROPHET,
                Victory.getNumSettledTheologiansInKyiv(),
                2,
            )
        else:
            for iBuilding, iRequired in ((Building.ORTHODOX_CATHEDRAL, 2), (Building.ORTHODOX_MONASTERY, 8)):
                self.addBuildingSlots(0, iBuilding, iRequired)
        # UHV2: 10 of the listed provinces (1200AD start: 6 provinces controlled in 1362)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            self.addBar(1, Victory.getNumControlledProvinces(Civ.KIEV), 6, text("TXT_KEY_UHV_PROVINCES"))
        else:
            sText2 += self.getProvinceString(Victory.tKievControl, 1, 10)
        # UHV3: 25000 food
        self.addBar(
            2, pPlayer.getUHVCounter(2), 25000, text("TXT_KEY_UHV_BAR_FOOD"), pPlayer.calculateTotalYield(YieldTypes.YIELD_FOOD),
            self.measureIcon("food"),
        )
        return [sText1, sText2, sText3]

    def getHungaryText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tHungaryControl, 0)
        # UHV2: no Ottoman cities - the Ottoman cities you have seen there by name, on the map too (as SWE3)
        iTeam = pPlayer.getTeam()
        lOttoman = []
        if gc.getPlayer(Civ.OTTOMAN).isAlive():
            for city in cities.owner(Civ.OTTOMAN).entities():
                if city.getProvinceID() in Victory.tHungaryControlII and city.isRevealed(iTeam, False):
                    lOttoman.append(city)
        # HHG (goal kind 4): table - the Ottoman cities red, then the independent / barbarian cities there yellow
        lAtRisk = []
        for iMinor in [Civ.INDEPENDENT, Civ.INDEPENDENT_2, Civ.INDEPENDENT_3, Civ.INDEPENDENT_4, Civ.BARBARIAN]:
            if not gc.getPlayer(iMinor).isAlive():
                continue
            for city in cities.owner(iMinor).entities():
                if city.getProvinceID() in Victory.tHungaryControlII and city.isRevealed(iTeam, False):
                    lAtRisk.append(city)
        if turn() <= year(civilization(Civ.OTTOMAN).date.birth):
            # (user 2026-12-11) the Ottomans not born yet: only their greyed civ button - its own hover (the civ help)
            # names the start year
            iCivType = gc.getPlayer(Civ.OTTOMAN).getCivilizationType()
            self.addButton(
                1, gc.getCivilizationInfo(iCivType).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCivType, -1, "missing"
            )
        else:
            if lOttoman or lAtRisk:
                self.addCityTable(
                    1, lOttoman, STATE_RGB[STATE_FOREIGN], lAtRisk, STATE_RGB[STATE_PART], Victory.tHungaryControlII
                )
            if not lOttoman:
                sText2 += self.colored(text("TXT_KEY_UHV_NO_OTTOMAN_CITIES"), STATE_RGB[STATE_HELD])
        # UHV3: first to adopt Religious Tolerance
        # HHG (goal kind 12): the civic's tech while missing >> the civic (greyed until it can be adopted)
        iCivic = Civic.FREE_RELIGION
        iTech = gc.getCivicInfo(iCivic).getTechPrereq()
        szCivic = gc.getCivicInfo(iCivic).getButton()
        if iTech >= 0 and not gc.getTeam(iTeam).isHasTech(iTech):
            self.addTechButton(2, iTech)
            self.addButton(2, None, WidgetTypes.WIDGET_GENERAL, -1, -1, "sep")
        if pPlayer.canDoCivics(iCivic):
            self.addButton(2, szCivic, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iCivic, -1, "open")
        else:
            self.addButton(2, szCivic, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIVIC, iCivic, -1, "missing")
        return [sText1, sText2, sText3]

    def getSpainText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        # HHG: no grey hint (user 2026-12-11: missionaries / Inquisitors are common play, the table shows what to do)
        sText1 += self.addReligionCityTable(0, Victory.tSpainConvert, Religion.CATHOLICISM, True)  # HHG: goal kind 5
        # UHV2: at least 3 colonies and more than anyone else
        self.addColonySlots(1, 3)
        sText2 += self.getCivRankingString(text("TXT_KEY_UHV_COLONIES"), Victory.getNumRealColonies)
        # UHV3: be Catholic (own row), Catholic nations with most land and population (two bar rows)
        sText3 = self.getHelpLine("TXT_KEY_UHV_SPN3_HELP")
        # the state religion first, as in the goal sentence (user 2026-12-11)
        self.dExtras[2]["toplines"].append(
            text("TXT_KEY_CIVIC_STATE_RELIGION") + u":  " + self.determineColor(
                gc.getPlayer(self.iActivePlayer).getStateReligion() == Religion.CATHOLICISM,
                self.religionName(Religion.CATHOLICISM),
            )
        )
        lLand = [0, 0, 0, 0, 0, 0]  # Prot, Islam, Cath, Orth, Jew, Pagan
        lPop = [0, 0, 0, 0, 0, 0]
        for iLoopPlayer in civilizations().majors().ids():
            pLoopPlayer = gc.getPlayer(iLoopPlayer)
            iStateReligion = pLoopPlayer.getStateReligion()
            if iStateReligion > -1:
                lLand[iStateReligion] += pLoopPlayer.getTotalLand()
                lPop[iStateReligion] += pLoopPlayer.getTotalPopulation()
            else:
                lLand[5] += pLoopPlayer.getTotalLand()
                lPop[5] += pLoopPlayer.getTotalPopulation()
        pBarbarian = gc.getPlayer(Civ.BARBARIAN)
        lLand[5] += pBarbarian.getTotalLand()
        lPop[5] += pBarbarian.getTotalPopulation()
        for iIndyCiv in [Civ.INDEPENDENT, Civ.INDEPENDENT_2, Civ.INDEPENDENT_3, Civ.INDEPENDENT_4]:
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
                            lPop[iReligion] += pCity.getPopulation() / pCity.getReligionCount()
        # HHG: two bars split by religion (land, population) in the religion colours, the leader in the label
        for lValues, sKey in ((lLand, "TXT_KEY_UHV_SEG_LAND"), (lPop, "TXT_KEY_UHV_SEG_POPULATION")):  # HHG: short labels
            iTotal = 0
            for iValue in lValues:
                iTotal += iValue
            dShares = {}
            for iReligion in range(len(lValues)):
                iKey = iReligion
                if iReligion == 5:
                    iKey = -1
                dShares[iKey] = 0
                if iTotal > 0:
                    dShares[iKey] = lValues[iReligion] * 100 / iTotal
            self.addShareBar(2, dShares, Religion.CATHOLICISM, text(sKey, u"").strip())  # HHG: share bar (user 2026-12-11)
        return [sText1, sText2, sText3]

    def getDenmarkText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1, UHV2 (1200AD start UHV1: The Treaty of Ribe - Holstein in 1460)
        if Victory.get_scenario() == Victory.Scenario.i1200AD:
            sText1 += self.getProvinceString(Victory.tDenmarkControl1200AD, 0)
        else:
            sText1 += self.getProvinceString(Victory.tDenmarkControlI, 0)
        sText2 += self.getProvinceString(Victory.tDenmarkControlIII, 1)
        # UHV3: 3 colonies and both trading companies
        sText3 += self.getCompanyGoal(2, 3)
        return [sText1, sText2, sText3]

    def getCompanyGoal(self, iGoal, iColonies):
        self.addColonySlots(iGoal, iColonies)
        for iProject in (Project.WEST_INDIA_COMPANY, Project.EAST_INDIA_COMPANY):
            self.addProjectButton(iGoal, iProject)
        return ""

    def getScotlandText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 10 forts, 4 castles
        self.addCountSlots(
            0,
            gc.getImprovementInfo(Improvement.FORT).getButton(),
            WidgetTypes.WIDGET_PEDIA_JUMP_TO_IMPROVEMENT,
            Improvement.FORT,
            pPlayer.getImprovementCount(Improvement.FORT),
            10,
        )
        self.addBuildingSlots(0, Building.CASTLE, 4)
        # UHV2: 1500 attitude points with France
        sText2 = self.getHelpLine("TXT_KEY_UHV_SCO2_HELP")
        self.addBar(1, pPlayer.getUHVCounter(1), 1500, text("TXT_KEY_UHV_BAR_ATTITUDE"), Victory.getScotlandAttitudeGain())
        # UHV3
        sText3 += self.getProvinceString(Victory.tScotlandControl, 2)
        return [sText1, sText2, sText3]

    def getPolandText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: most food in one year between 1500 and 1520
        # (user 2026-12-11) before 1500: the counter counts to the start year, a row "... bis zum Startjahr 1500 n.Chr.";
        # the ranking stays below as preparation help
        self.setUntilStart(0, 1500)
        sText1 += self.getCivRankingString(
            text("TXT_KEY_UHV_FOOD_PRODUCTION"),
            lambda i: gc.getPlayer(i).calculateTotalYield(YieldTypes.YIELD_FOOD),
            None,
            None,
            self.measureIcon("food"),
        )
        # UHV2: 12 cities in the listed provinces
        sText2 += self.getCityProvinceString(Victory.tPolishControl, 1, 12)
        # UHV3: 3 Catholic, 3 Orthodox, 2 Protestant cathedrals, 2 Jewish quarters (counted when built)
        iCounter = pPlayer.getUHVCounter(2)
        iJewish = iCounter % 100
        if iJewish == 99:  # Kazimierz built
            iJewish = 2
        for iBuilding, iRequired, iHave in (
            (Building.CATHOLIC_CATHEDRAL, 3, (iCounter / 10000) % 10),
            (Building.ORTHODOX_CATHEDRAL, 3, (iCounter / 1000) % 10),
            (Building.PROTESTANT_CATHEDRAL, 2, (iCounter / 100) % 10),
            (Building.JEWISH_QUARTER, 2, iJewish),
        ):
            self.addBuildingSlots(2, iBuilding, iRequired, iHave)
        return [sText1, sText2, sText3]

    def getGenoaText(self):
        iPlayer = self.iActivePlayer
        pPlayer = gc.getPlayer(iPlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tGenoaControl, 0)
        # UHV2: largest foreign trade
        sText2 = self.getHelpLine("TXT_KEY_UHV_GEN2_HELP")
        sText2 += self.getCivRankingString(text("TXT_KEY_UHV_IMPORT_EXPORT"), self.getTrade, None, None, self.measureIcon("trade"))
        # UHV3: 8 banks and all Bank of St. George cities
        iBankCount = 0
        for city in cities.owner(iPlayer).entities():
            if (
                city.getNumRealBuilding(Building.BANK) > 0
                or city.getNumRealBuilding(Building.GENOA_BANK) > 0
                or city.getNumRealBuilding(Building.ENGLISH_ROYAL_EXCHANGE) > 0
            ):
                iBankCount += 1
        self.addBuildingSlots(2, Building.GENOA_BANK, 8, iBankCount)
        iCompanyCities = pPlayer.countCorporations(Company.ST_GEORGE)
        sText3 += (
            text("TXT_KEY_UHV_COMPANIES")
            + ": "
            + self.determineColor(iCompanyCities == companies[Company.ST_GEORGE].limit, str(iCompanyCities))
        )
        return [sText1, sText2, sText3]

    def getTrade(self, iCiv):
        pCiv = gc.getPlayer(iCiv)
        return pCiv.calculateTotalImports(YieldTypes.YIELD_COMMERCE) + pCiv.calculateTotalExports(
            YieldTypes.YIELD_COMMERCE
        )

    def getMoroccoText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tMoroccoControl, 0)
        # UHV2: three cities with 5000 culture
        victory = gc.getVictoryInfo(4)  # Cultural victory
        ourBestCities = self.getListCultureCities(iPlayer)[0 : victory.getNumCultureCities()]
        # HHG (notes row 206): one row - per city its icon and a small culture bar (turns from its culture per turn),
        # missing cities as greyed icons at the normal icon spacing (no second text line: no scroll bar)
        for i in range(3):
            if len(ourBestCities) > i:
                pCity = ourBestCities[i][1].GetCy()  # HHG: PyCity wrapper -> CyCity (getCommerceRateTimes100)
                self.addCityBar(1, (pCity.getX(), pCity.getY()), ourBestCities[i][0], 5000, self.getCityCultureGain(pCity))
            else:
                self.addCityBar(1, None, 0, 5000, None)
        # UHV3: destroy or vassalize Castile, Portugal and Aragon
        self.addCivTargets(2, [Civ.CASTILE, Civ.PORTUGAL, Civ.ARAGON])  # HHG: goal kind 13b
        return [sText1, sText2, sText3]

    def getEnglandText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tEnglandControl, 0)
        # UHV2: 7 colonies
        self.addColonySlots(1, 7)
        # UHV3 (goal kind 12): the techs of the cheapest way you can research now >> the target, "noch N Technologien"
        iTarget = Technology.INDUSTRIAL_TECH
        tPath = self.getTechPath([iTarget])
        lNow = []
        if tPath is not None:
            lNow = [iTech for iTech in tPath[0] if iTech != iTarget]
        for iTech in lNow:
            self.addTechButton(2, iTech)
        if lNow:
            self.addButton(2, None, WidgetTypes.WIDGET_GENERAL, -1, -1, "sep")
        self.addTechButton(2, iTarget)
        if tPath is not None and tPath[1] > 0:
            sText3 += text("TXT_KEY_UHV_TECHS_LEFT", tPath[1])
        return [sText1, sText2, sText3]

    def getPortugalText(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 3 cities settled on the islands, 2 in Morocco/Tetouan/Oran (counted when founded)
        iCounter = pPlayer.getUHVCounter(0)
        iIslands = iCounter % 100
        iAfrica = iCounter / 100
        # HHG (user 2026-12-22): two columns - the island slots and the North Africa slots in one row, each province list
        # under its own slots, without labels (the labels repeated the province names)
        sText1 = self.getHelpLine("TXT_KEY_UHV_POR1_HELP")  # HHG: only founded cities count; conquer and raze where blocked
        self.getCityProvinceString(Victory.tPortugalControlI, 0, 3, iIslands, None, True, True)
        self.getCityProvinceString(Victory.tPortugalControlII, 0, 2, iAfrica, None, True, True)
        # UHV2: lose no city
        sText2 = self.getHelpLine("TXT_KEY_UHV_POR2_HELP") + self.getNoCitiesLostLine()  # HHG: + the status line
        # UHV3: 5 colonies
        self.addColonySlots(2, 5)
        return [sText1, sText2, sText3]

    def getAragonText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tAragonControlI, 0)
        # UHV2: 12 Consulates of the Sea, 30 trade ships
        sText2 = self.getHelpLine("TXT_KEY_UHV_ARG2_HELP")
        self.addBuildingSlots(1, Building.ARAGON_SEAPORT, 12)
        self.addBar(1, getNumberCargoShips(Civ.ARAGON), 30, text("TXT_KEY_UHV_TRADE_SHIPS"))
        # UHV3
        sText3 += self.getProvinceString(Victory.tAragonControlII, 2)
        return [sText1, sText2, sText3]

    def getSwedenText(self):
        iPlayer = self.iActivePlayer
        pPlayer = gc.getPlayer(iPlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 6 cities in Norrland, Osterland and Karelia
        sText1 += self.getCityProvinceString(Victory.tSwedenControl, 0, 6)
        # UHV2: raze 5 Catholic cities
        szCity = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_CITYSELECTION").getPath()
        self.addCountSlots(1, szCity, WidgetTypes.WIDGET_GENERAL, -1, pPlayer.getUHVCounter(1), 5)
        # UHV3: every coastal city on the Baltic - the foreign ones by name, on the map too
        lForeign = UniquePowers.getForeignCitiesOnBaltic(iPlayer, True)
        if lForeign:
            sText3 += text("TXT_KEY_UHV_BALTIC_FOREIGN") + ":"
            for city in lForeign:
                sText3 += "  " + self.colored(
                    city.getName() + " (" + gc.getPlayer(city.getOwner()).getCivilizationShortDescription(0) + ")",
                    STATE_RGB[STATE_FOREIGN],
                )
                self.dExtras[2]["plots"].append((city.getX(), city.getY(), "COLOR_RED"))
        else:
            sText3 += self.colored(text("TXT_KEY_UHV_BALTIC_ALL_OWN"), STATE_RGB[STATE_HELD])
        return [sText1, sText2, sText3]

    def getPrussiaText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tPrussiaControlI, 0)
        # UHV2: two cities from each listed civ (a dead civ is no longer required)
        # HHG (goal kind 13c): one icon per civ - 0 greyed, 1 pulsing, 2 normal; a destroyed civ as its flag
        iConqRaw = gc.getPlayer(Civ.PRUSSIA).getUHVCounter(1)
        lCounts = []
        for iI in range(len(Victory.tPrussiaDefeat)):
            lCounts.append((iConqRaw / pow(10, iI)) % 10)
        # (user 2026-12-21, as Poland UHV1) before 1650 the row "... bis zum Startjahr 1650 n.Chr." with the turns to it
        # and the civ icons below it (all greyed); the row disappears in 1650
        self.setUntilStart(1, 1650)
        self.addCivCityCounts(1, list(Victory.tPrussiaDefeat), lCounts, 2)
        # UHV3: 15 Great People settled in the capital
        sText3 = self.getHelpLine("TXT_KEY_UHV_PRU3_HELP")
        pCapital = gc.getPlayer(iPlayer).getCapitalCity()
        iGPStart = CvUtil.findInfoTypeNum(gc.getSpecialistInfo, gc.getNumSpecialistInfos(), "SPECIALIST_GREAT_PRIEST")
        iGPEnd = CvUtil.findInfoTypeNum(gc.getSpecialistInfo, gc.getNumSpecialistInfos(), "SPECIALIST_GREAT_SPY")
        # (user 2026-12-11) one icon per settled Great Person in its own type, then empty slots up to 15 - any type counts
        iCounter = 0
        if not pCapital.isNone():
            for iType in range(iGPStart, iGPEnd + 1):
                for i in range(pCapital.getFreeSpecialistCount(iType)):
                    if iCounter < 15:
                        self.addButton(
                            2, gc.getSpecialistInfo(iType).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_SPECIALIST, iType,
                            -1, "done",
                        )
                    iCounter += 1
        szEmpty = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_EMPTY").getPath()
        for i in range(max(0, 15 - iCounter)):
            self.addButton(2, szEmpty, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")
        # HHG (user 2026-12-21): the Great People symbol on every empty slot instead of a row label
        self.dExtras[2]["slotsymbol"] = self.measureIcon("greatpeople")
        return [sText1, sText2, sText3]

    def getLithuaniaText(self):
        iPlayer = self.iActivePlayer
        pPlayer = gc.getPlayer(iPlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 2500 culture without a state religion
        self.addBar(0, pPlayer.getUHVCounter(0), 2500, u"", pPlayer.countCultureProduced(), self.measureIcon("culture"))
        # UHV2: most territory in Europe
        sText2 += self.getCivRankingString(
            text("TXT_KEY_UHV_CONTROL_TERRITORY"), self.getTerritoryPermille, None, self.permilleText
        )
        # UHV3
        self.addCivTargets(2, [Civ.MOSCOW, Civ.NOVGOROD, Civ.PRUSSIA])  # HHG: goal kind 13b
        return [sText1, sText2, sText3]

    def permilleText(self, iValue):
        return u"%d.%d%%" % (iValue / 10, iValue % 10)

    def getTerritoryPermille(self, iCiv):
        iCount, iTotal = Victory.getTerritoryPercentEurope(iCiv, True)
        if iTotal <= 0:
            return 0
        return iCount * 1000 / iTotal

    def getAustriaText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tAustriaControl, 0)
        # UHV2: 3 vassals - their leaders as buttons, then empty slots
        iCount = 0
        for iLoopPlayer in civilizations().majors().ids():
            pLoopPlayer = gc.getPlayer(iLoopPlayer)
            if iLoopPlayer != iPlayer and pLoopPlayer.isAlive():
                if gc.getTeam(pLoopPlayer.getTeam()).isVassal(iPlayer):
                    iCount += 1
                    self.addButton(
                        1,
                        gc.getLeaderHeadInfo(pLoopPlayer.getLeaderType()).getButton(),
                        WidgetTypes.WIDGET_LEADERHEAD,  # HHG: the game's leader hover
                        iLoopPlayer,
                        -1,
                        "done",
                    )
        szEmpty = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_EMPTY").getPath()
        for i in range(3 - iCount):
            self.addButton(1, szEmpty, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")
        # UHV3: highest score
        sText3 += self.getCivRankingString(text("TXT_KEY_UHV_RANK_SCORE"), self.getScore)
        return [sText1, sText2, sText3]

    def getTurkeyText(self):
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1
        sText1 += self.getProvinceString(Victory.tOttomanControlI, 0)
        # UHV2: four named wonders
        for iWonder in Victory.tOttomanWonders:
            self.addBuildingSlots(1, iWonder, 1)
        # UHV3
        sText3 += self.getProvinceString(Victory.tOttomanControlII, 2)
        return [sText1, sText2, sText3]

    def getMoscowText(self):
        iPlayer = self.iActivePlayer
        pPlayer = gc.getPlayer(iPlayer)
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: no barbarian cities in Russia and Ukraine
        # HHG (goal kind 4): the barbarian cities you have seen there as a table; none: the green list
        iTeam = pPlayer.getTeam()
        lBarb = []
        for city in cities.owner(Civ.BARBARIAN).entities():
            if city.getProvinceID() in Victory.tMoscowControl and city.isRevealed(iTeam, False):
                lBarb.append(city)
        if lBarb:
            self.addCityTable(0, lBarb, STATE_RGB[STATE_FOREIGN], [], u"", Victory.tMoscowControl)
        else:
            sText1 += self.getNotCivProvinceString(Civ.BARBARIAN, "TXT_KEY_CONCEPT_BARBARIANS", Victory.tMoscowControl, 0)
        # UHV2: 25% of Europe
        iTotalLand = gc.getMap().getLandPlots()
        iPercent = 0
        if iTotalLand > 0:
            iPercent = pPlayer.getTotalLand() * 100 / iTotalLand
        self.addBar(1, iPercent, 25, text("TXT_KEY_UHV_BAR_LAND"), None, u"%")
        # UHV3: Constantinople or an Atlantic Access resource
        sText3 = self.getHelpLine("TXT_KEY_UHV_MOS3_HELP")
        iNumAccess = pPlayer.countCultBorderBonuses(Bonus.ACCESS)
        tConstantinople = civilization(Civ.BYZANTIUM).location.capital
        # HHG (goal kind 6, an "or" goal): 3D view of Constantinople, "oder", the Atlantic Access icon; owner line
        self.setCityView(2, tConstantinople)
        self.addButton(
            2, gc.getBonusInfo(Bonus.ACCESS).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, Bonus.ACCESS, -1,
            (iNumAccess > 0 and "done") or "missing",
        )
        sText3 += self.getOwnerLine(tConstantinople)
        return [sText1, sText2, sText3]

    def getDutchText(self):
        iPlayer = self.iActivePlayer
        sText1, sText2, sText3 = self.getEmptyTexts()
        # UHV1: 5 Great Merchants settled in Amsterdam
        tAmsterdam = civilization(iPlayer).location.capital
        pPlot = gc.getMap().plot(tAmsterdam[0], tAmsterdam[1])
        self.addCityButton(0, tAmsterdam)
        sResult = self.checkCity(tAmsterdam, iPlayer, text("TXT_KEY_CITY_NAME_AMSTERDAM"))
        if sResult == -1:
            iNumMerchants = pPlot.getPlotCity().getFreeSpecialistCount(Specialist.GREAT_MERCHANT)
            self.addCountSlots(
                0,
                gc.getSpecialistInfo(Specialist.GREAT_MERCHANT).getButton(),
                WidgetTypes.WIDGET_PEDIA_JUMP_TO_SPECIALIST,
                Specialist.GREAT_MERCHANT,
                iNumMerchants,
                5,
            )
        else:
            sText1 += sResult
        # UHV2: 3 colonies and both trading companies
        sText2 += self.getCompanyGoal(1, 3)
        # UHV3: richest
        sText3 += self.getCivRankingString(
            text("TXT_KEY_UHV_GOLD"), lambda i: gc.getPlayer(i).getGold(), None, None, self.measureIcon("gold")
        )
        return [sText1, sText2, sText3]

    # HHG - start: goal blocks (layout 2026-12-11, after the user's RFC screen): the goal sentence as heading on the
    # screen background, below it a blue box with the state symbol as bullet (left, centred) and one text block in a
    # fixed order: 1 the list ("Provinzen: ..." / city line, "show on map" at its end), 2 the progress ("(noch N
    # Runden)", then icons or bars of fixed width), 3 other texts, 4 grey help lines last. The box is as high as its
    # lines; the victory condition table below starts after the last block.
    def getGoalTitle(self, iUHV):
        # HHG: the full goal sentence (1200AD variant included); its coloured title (the first <color> part) in bold
        # (user 2026-12-18; the game font has bold only for sizes 3 and 4, the sentence uses 3)
        sTitle = Victory.getUHVText(self.iActivePlayer, iUHV)
        return re.sub(u"(<color=[^>]*>.*?</color>)", u"<font=3b>\\1</font>", sTitle, 1)

    def getGoalSymbol(self, iUHV):
        iGoal = gc.getPlayer(self.iActivePlayer).getUHV(iUHV)
        if iGoal == 1:
            return u"<font=5>%c</font>" % CyGame().getSymbolID(FontSymbols.HAPPY_CHAR)
        if iGoal == 0:
            return u"<font=5>%c</font>" % CyGame().getSymbolID(FontSymbols.UNHAPPY_CHAR)
        return u"<font=5>%c</font>" % CyGame().getSymbolID(FontSymbols.SILVER_STAR_CHAR)

    def isGreyLine(self, sLine):
        return sLine.startswith(u"<font=2><color=142,148,124>")

    def layoutGoals(self):
        # HHG: fixed layout (user 2026-12-11): every goal block = heading (2 lines) + box with 3 fixed slots
        # (list | progress | other texts + grey help); only the texts and extras of the active civ are prepared here
        pPlayer = gc.getPlayer(self.iActivePlayer)
        self.lCityJumps = []  # HHG: city tiles of the goal city icons
        Victory.lCityJumps = self.lCityJumps  # HHG: the tooltips of the goal city icons read it (BUG/WidgetUtil.py)
        self.lHelpTexts = self.getCivHelpsTexts()
        self.lGoalLayout = []
        # blocks one below the other: heading + box + gap; the box height is fixed per goal kind
        iY = self.Y_GOALS_TOP + self.H_UHV_TITLE  # HHG: below the title line "HISTORICAL"
        for iUHV in range(3):
            d = {"title": self.getGoalTitle(iUHV), "state": pPlayer.getUHV(iUHV), "other": [], "grey": [],
                 "turns": Victory.getUHVTurnsLeft(self.iActivePlayer, iUHV),
                 "turnsoverride": self.dExtras[iUHV]["turnsoverride"],
                 "y": iY}
            if d["state"] == -1:
                for sLine in self.lHelpTexts[iUHV].split(u"\n"):
                    sLine = sLine.strip()
                    if not sLine:
                        continue
                    if self.isGreyLine(sLine):
                        d["grey"].append(sLine)
                    else:
                        d["other"].append(sLine)
            d["boxH"] = self.H_GOAL_BOX  # one height for every box (user 2026-12-11: 114 for all)
            if d["turnsoverride"] >= 0:
                d["turns"] = d["turnsoverride"]  # before a start year: the turns until the start
            # heading (measure A, user 2026-12-11, confirmed in game): the measured width against the text box minus 10 px
            iTitleW = self.textWidth(d["title"])
            mBold = re.search(u"<font=3b>(.*?)</font>", d["title"])
            if mBold:
                iTitleW += self.textWidth(mBold.group(1)) / 10  # HHG: the bold title is about 10% wider (estimate)
            iLimit = self.W_UHV1 - 20 - 10
            iTitleLines = 1
            if iTitleW > iLimit:
                iTitleLines = 2
            d["titleH"] = iTitleLines * self.H_GOAL_LINE + 4
            self.lGoalLayout.append(d)
            iY += d["titleH"] + d["boxH"] + self.H_GOAL_GAP  # real heading height (user 2026-12-11)
        self.X_COL2 = self.X_GOAL_TEXT + self.textWidth(text("TXT_KEY_UHV_TURNS_LEFT", 999)) + 20  # column 2
        self.Y_AREA_VC = iY + 11
        self.H_AREA_VC = max(self.H_AREA_VC_MIN, self.Y_TABLE_BOTTOM - self.Y_AREA_VC)

    def drawCleanerVictoryConditions(self):
        Victory.lShareBarHelp = []
        # HHG: tree layout (user 2026-12-11): column 0 the star (the goal), column 1 the deadline ("(noch N Runden)",
        # empty without a deadline), column 2 the sub-goals, one row each; every level centred on the level after it,
        # the whole tree centred in the box (114 px); grey hints are the hover text of the heading
        screen = self.getScreen()
        iX = self.X_UHV1
        iW = self.W_UHV1
        Victory.lHeadingHelp = []
        # HHG (user 2026-12-18): one title line for the historical victory, as the table has one per victory type
        iHistorical = gc.getInfoTypeForString("VICTORY_HISTORICAL")
        if iHistorical >= 0:
            screen.setLabel(
                self.getNextWidgetName(), "Background",
                u"<font=4b>" + gc.getVictoryInfo(iHistorical).getDescription().upper() + u"</font>",
                CvUtil.FONT_LEFT_JUSTIFY, iX + 10, self.Y_GOALS_TOP, -0.1, FontTypes.GAME_FONT,
                WidgetTypes.WIDGET_GENERAL, -1, -1,
            )
        for iUHV in range(3):
            d = self.lGoalLayout[iUHV]
            # HHG (user 2026-12-18): one box per goal - the goal sentence at its top (12 px below the edge), the 114 px area
            # of the rows below it; same overall height as the former heading panel + box
            iTitleH = d["titleH"]
            d["help"] = -1
            if d["grey"]:
                Victory.lHeadingHelp.append(re.sub(u"<[^>]*>", u"", u"\n".join(d["grey"])))
                d["help"] = len(Victory.lHeadingHelp) - 1
            iBoxY = d["y"] + iTitleH
            iBoxH = d["boxH"]
            szPanel = self.getNextWidgetName()
            screen.addPanel(szPanel, "", "", True, True, iX, d["y"], iW, iTitleH + iBoxH, PanelStyles.PANEL_STYLE_MAIN)
            screen.addMultilineText(
                self.getNextWidgetName(), d["title"], iX + 10, d["y"] + 12, iW - 20, iTitleH,
                WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY,
            )
            try:
                self.drawGoalTree(screen, iUHV, d, szPanel, iX, iW, iBoxY)
            except:
                traceback.print_exc()

    # HHG - start: the rows of a goal (sub-goals) from what the civ function prepared: icon row, bars, share bars,
    # table, city view, then the text lines (province list, ranking lines, other lines)
    def getGoalRows(self, iUHV, d):
        dExtras = self.dExtras[iUHV]
        iTextW = self.W_UHV1 - self.X_COL2 - 12
        lRows = []
        if dExtras["cityview"]:
            return [{"type": "view", "h": 74}]
        # text rows that come first (a goal's first condition, e.g. SPN3 the state religion)
        for sLine in dExtras["toplines"]:
            lRows.append({"type": "text", "h": self.H_GOAL_LINE, "text": sLine})
        if dExtras["grid"]:
            # a table of up to 4 visible rows (about 24 px each)
            iLines = min(4, len(dExtras["grid"]))
            lRows.append({"type": "grid", "h": iLines * 24 + 4})
        if dExtras["buttons"]:
            sLabel = dExtras["rowlabel"]
            if sLabel and not sLabel.endswith(u":") and len(re.sub(u"<[^>]*>", u"", sLabel)) > 1:
                sLabel += u":"  # a text label gets a colon, an icon label not
            lRows.append({"type": "icons", "h": self.H_GOAL_ROW, "label": sLabel})
            if dExtras["provcolumns"]:
                lRows.append({"type": "provcols", "h": self.H_GOAL_LINE})  # HHG: province lists under their slot groups
        if dExtras["citybars"]:
            lRows.append({"type": "citybars", "h": self.H_GOAL_ROW})
        for tBar in dExtras["bars"]:
            sLabel = tBar[2]
            if sLabel and not sLabel.endswith(u":"):
                sLabel += u":"
            if not sLabel and len(tBar) > 4 and tBar[4]:
                sLabel = tBar[4]  # the icon as the label (user 2026-12-11: one icon per line)
            lRows.append({"type": "bar", "h": self.H_GOAL_BAR + 4, "label": sLabel, "bar": tBar})
        for tBar in dExtras["sharebars"]:
            sLabel = tBar[1]
            if sLabel and not sLabel.endswith(u":"):
                sLabel += u":"
            lRows.append({"type": "share", "h": self.H_GOAL_BAR + 4, "label": sLabel, "bar": tBar})
        for tList in dExtras["provlists"]:
            iLines = min(2, len(self.layoutProvinceList(tList[0], tList[1], iTextW)))
            lRows.append({"type": "provlist", "h": self.H_GOAL_LINE + (iLines - 1) * self.H_PROV_LINE_STEP, "provlist": tList})
        lLines = []
        if dExtras["list"]:
            lLines.append(dExtras["list"])
        lLines.extend(d["other"])
        for sLine in lLines:
            if u"\t" in sLine:
                lRows.append({"type": "ranking", "h": self.H_GOAL_LINE, "parts": sLine.split(u"\t")})
                continue
            iLines = min(2, self.textLines(sLine, iTextW))
            lRows.append({"type": "text", "h": iLines * self.H_GOAL_LINE, "text": sLine})
        return lRows

    def drawGoalTree(self, screen, iUHV, d, szPanel, iX, iW, iBoxY):
        iBoxH = d["boxH"]
        iRight = iX + iW - 12
        xCol1 = iX + self.X_GOAL_TEXT
        xCol2 = iX + self.X_COL2
        # a finished goal: the state symbol and "Erfuellt" / "Fehlgeschlagen" in column 1, column 2 empty
        if d["state"] != -1:
            iCentre = iBoxY + iBoxH / 2
            self.drawStar(screen, iUHV, iX, iCentre)
            if d["state"] == 1:
                sState = u"<color=0,255,0>%s</color>" % text("TXT_KEY_VICTORY_SCREEN_ACCOMPLISHED")
            else:
                sState = u"<color=255,54,6>%s</color>" % text("TXT_KEY_VICTORY_SCREEN_FAILED")
            self.rowLabel(screen, szPanel, iX, iBoxY, sState, xCol1, iCentre - self.H_GOAL_LINE / 2)
            return
        dExtras = self.dExtras[iUHV]
        lRows = self.getGoalRows(iUHV, d)
        # height of the tree: the rows one under the other, 4 px apart; centred in the box (at least the top margin)
        iTreeH = 0
        for dRow in lRows:
            iTreeH += dRow["h"]
        if lRows:
            iTreeH += (len(lRows) - 1) * 4
        iTop = max(iBoxY + 2, iBoxY + (iBoxH - iTreeH) / 2)
        iCentre = iTop + iTreeH / 2
        if not lRows:
            iCentre = iBoxY + iBoxH / 2
        # the goal's hint (user 2026-12-11): on the label of the first row that has one, else on the turn counter, else
        # on the star - a small widget, so the tooltip appears next to the mouse
        iHelp = d.get("help", -1)
        iHintRow = -1
        if iHelp >= 0:
            for i in range(len(lRows)):
                if lRows[i].get("label") or (lRows[i]["type"] == "ranking" and lRows[i]["parts"][0]):
                    iHintRow = i
                    break
        iCounterHelp = -1
        iStarHelp = -1
        if iHelp >= 0 and iHintRow < 0:
            if d["turns"] >= 0:
                iCounterHelp = iHelp
            else:
                iStarHelp = iHelp
        # column 0: the star, centred on the whole tree; column 1: the deadline, centred on its rows
        self.drawStar(screen, iUHV, iX, iCentre, iStarHelp)
        if d["turns"] >= 0:
            self.rowLabel(
                screen, szPanel, iX, iBoxY, text("TXT_KEY_UHV_TURNS_LEFT", d["turns"]), xCol1, iCentre - self.H_GOAL_LINE / 2,
                iCounterHelp,
            )
        # column 2: labels first, icons and bars of the box start at one edge after the longest label
        iLabelW = 0
        for dRow in lRows:
            if dRow.get("label"):
                iLabelW = max(iLabelW, self.textWidth(dRow["label"]))
            if dRow["type"] == "ranking" and dRow["parts"][0]:
                iLabelW = max(iLabelW, self.textWidth(dRow["parts"][0]))
        xContent = xCol2
        if iLabelW > 0:
            xContent = xCol2 + iLabelW + 12
        lRankCols = self.getRankingColumns([dRow["parts"] for dRow in lRows if dRow["type"] == "ranking"], iLabelW)
        y = iTop
        for iRow in range(len(lRows)):
            dRow = lRows[iRow]
            sType = dRow["type"]
            iH = dRow["h"]
            iRowHelp = -1
            if iRow == iHintRow:
                iRowHelp = iHelp
            if dRow.get("label"):
                self.rowLabel(screen, szPanel, iX, iBoxY, dRow["label"], xCol2, y + (iH - self.H_GOAL_LINE) / 2, iRowHelp)
            if sType == "icons":
                self.drawGoalButtons(
                    screen, dExtras["buttons"], u"", xContent, y, iRight - xContent, szPanel, iX, iBoxY,
                    y + (iH - self.H_GOAL_LINE) / 2, dExtras.get("slotsymbol", u""),
                    self.getColumnGroupX(dExtras, xContent),
                )
            elif sType == "provcols":
                lGroupX = self.getColumnGroupX(dExtras, xContent)
                for iCol in range(len(dExtras["provcolumns"])):
                    self.drawProvinceList(screen, (u"", dExtras["provcolumns"][iCol]), lGroupX[iCol], y, iRight - lGroupX[iCol])
            elif sType == "citybars":
                self.drawCityBars(screen, dExtras["citybars"], xContent, y, iRight, szPanel, iX, iBoxY)
            elif sType == "bar":
                tBar = dRow["bar"]
                self.drawProgressBars(screen, [(tBar[0], tBar[1], u"", tBar[3], tBar[4])], xContent, iRight, y)
            elif sType == "share":
                tBar = dRow["bar"]
                self.drawShareBars(screen, [(tBar[0], u"", tBar[2], tBar[3])], xContent, iRight, y)
            elif sType == "ranking":
                self.drawRankingParts(screen, szPanel, iX, iBoxY, dRow["parts"], xCol2, y, lRankCols, iRowHelp)
            elif sType == "provlist":
                self.drawProvinceList(screen, dRow["provlist"], xCol2, y, iRight - xCol2)
            elif sType == "grid":
                self.drawCityGrid(screen, dExtras["grid"], xCol2, y, iRight - xCol2, iH)
            elif sType == "view":
                self.drawCityViewRow(screen, d, dExtras, szPanel, iX, iBoxY, xCol2, y, iRight)
            elif sType == "text":
                self.flowText(screen, dRow["text"], xCol2, y, iRight - xCol2, y + iH - self.Y_GOAL_BOX_PAD)
            y += iH + 4

    # HHG (POR1, user 2026-12-22): x of each slot group in the column layout - a group starts after the wider of the
    # previous group's slots and its province list (+ 24 px); None without province columns
    def getColumnGroupX(self, dExtras, xContent):
        lCols = dExtras["provcolumns"]
        if not lCols:
            return None
        lGroups = [0]
        for tButton in dExtras["buttons"]:
            if tButton[4] == "sep":
                lGroups.append(0)
            else:
                lGroups[-1] += 1
        lX = []
        x = xContent
        for iCol in range(len(lGroups)):
            lX.append(x)
            iW = lGroups[iCol] * self.W_GOAL_BUTTON_STEP + 8
            if iCol < len(lCols):
                iListW = 0
                for iProv, sName in lCols[iCol]:
                    iListW += self.textWidth(sName) + self.textWidth(u", ")
                iW = max(iW, iListW)
            x += iW + 24
        return lX

    # HHG (user 2026-12-11): a province list as single text pieces - the label, then every name (clickable) with its
    # comma - wrapped by hand into lines of the given width; returns [[(x, text, iProv or -1)]] per line
    def layoutProvinceList(self, sLabel, lNames, iWidth):
        lLines = [[]]
        x = 0
        lPieces = []
        if sLabel:
            lPieces.append((sLabel + u" ", -1))  # HHG: no label piece for the column lists (POR1)
        for i in range(len(lNames)):
            iProv, sName = lNames[i]
            lPieces.append((sName, iProv))
            if i < len(lNames) - 1:
                lPieces.append((u", ", -2))  # HHG (user 2026-12-18): no comma drawn, only its width as the gap
        # HHG (user 2026-12-19): a wrapped line starts under the first province name, not under the label
        iIndent = 0
        if sLabel:
            iIndent = self.textWidth(lPieces[0][0])
        for sPiece, iProv in lPieces:
            iPieceW = self.textWidth(sPiece)
            if x > iIndent and x + iPieceW > iWidth and iProv >= 0:
                lLines.append([])
                x = iIndent
            lLines[-1].append((x, sPiece, iProv))
            x += iPieceW
        return lLines

    def drawProvinceList(self, screen, tList, iX, iY, iWidth):
        sLabel, lNames = tList
        # the pieces are single text widgets, which start one space further left than the multi-line text boxes of the
        # other lines (user 2026-12-17, ARA2): shift them by the width of a space
        iInset = CyInterface().determineWidth(u"a a") - CyInterface().determineWidth(u"aa")
        iX += iInset
        iWidth -= iInset
        lLines = self.layoutProvinceList(sLabel, lNames, iWidth)
        for iLine in range(min(2, len(lLines))):
            for x, sPiece, iProv in lLines[iLine]:
                if iProv == -2:
                    continue
                if iProv >= 0:
                    screen.setText(
                        self.getNextWidgetName(), "Background", sPiece, CvUtil.FONT_LEFT_JUSTIFY, iX + x,
                        iY + iLine * self.H_PROV_LINE_STEP, -0.1, FontTypes.GAME_FONT, WidgetTypes.WIDGET_GENERAL,
                        PROVINCE_JUMP, iProv,
                    )
                else:
                    # HHG: label and commas as multi-line text boxes like rowLabel (a setText piece lights up on hover as
                    # if clickable, a setLabel sits higher than the text pieces); the boxes start one space further right
                    # than the text pieces, so they get no inset
                    screen.addMultilineText(
                        self.getNextWidgetName(), sPiece, iX - iInset + x, iY + iLine * self.H_PROV_LINE_STEP,
                        self.textWidth(sPiece) + 12, self.H_GOAL_LINE + 4, WidgetTypes.WIDGET_GENERAL, -1, -1,
                        CvUtil.FONT_LEFT_JUSTIFY,
                    )

    # HHG: the province tile nearest the middle of all its tiles (always inside the province)
    def getProvinceCentre(self, iProv):
        lPlots = []
        pMap = gc.getMap()
        for i in range(pMap.numPlots()):
            pPlot = pMap.plotByIndex(i)
            if pPlot.getProvinceID() == iProv:
                lPlots.append(pPlot)
        if not lPlots:
            return None
        iSumX = 0
        iSumY = 0
        for pPlot in lPlots:
            iSumX += pPlot.getX()
            iSumY += pPlot.getY()
        fX = float(iSumX) / len(lPlots)
        fY = float(iSumY) / len(lPlots)
        pBest = lPlots[0]
        fBest = -1.0
        for pPlot in lPlots:
            fDist = (pPlot.getX() - fX) * (pPlot.getX() - fX) + (pPlot.getY() - fY) * (pPlot.getY() - fY)
            if fBest < 0 or fDist < fBest:
                pBest = pPlot
                fBest = fDist
        return pBest

    # HHG (user 2026-12-11): ranking lines of a box in aligned columns - the label column and the 1st column as wide
    # as their widest entry; returns the x offsets of the columns
    def getRankingColumns(self, lPartLists, iMinLabelW=0):
        # iMinLabelW: the labels of the other rows of the box, so the 1st column starts where their icons/bars start
        lWidths = [iMinLabelW, 0]
        for lParts in lPartLists:
            for i in range(min(2, len(lParts))):
                lWidths[i] = max(lWidths[i], self.textWidth(lParts[i]))
        lCols = [0]
        x = 0
        for iWidth in lWidths:
            if iWidth > 0:
                x += iWidth + 12
            lCols.append(x)
        return lCols

    def drawRankingParts(self, screen, szPanel, iX, iBoxY, lParts, x0, y, lCols, iHelp=-1):
        for i in range(len(lParts)):
            if lParts[i]:
                iPartHelp = -1
                if i == 0:
                    iPartHelp = iHelp  # the goal's hint on the label (user 2026-12-11)
                self.rowLabel(screen, szPanel, iX, iBoxY, lParts[i], x0 + lCols[min(i, len(lCols) - 1)], y, iPartHelp)

    def drawStar(self, screen, iUHV, iX, iCentre, iHelp=-1):
        # the state symbol (font 5), its glyph centre on iCentre (3 px lower than the text box centre)
        screen.addMultilineText(
            self.getNextWidgetName(), self.getGoalSymbol(iUHV), iX + 16, iCentre - 13, 40, 36,
            WidgetTypes.WIDGET_GENERAL, (iHelp >= 0 and HEADING_HELP) or -1, iHelp, CvUtil.FONT_LEFT_JUSTIFY,
        )

    # HHG - end

    def flowText(self, screen, sText, x, y, w, iBottom):
        # returns the widget name (u"" if there was no room)
        if y >= iBottom:
            return u""
        szName = self.getNextWidgetName()
        screen.addMultilineText(
            szName, sText, x, y, w, iBottom - y + self.Y_GOAL_BOX_PAD,
            WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY,
        )
        return szName

    def textLines(self, sText, iWidth, bSmall=False):
        # lines a text needs at this width - a careful estimate: the text box loses about 20 px to its inner margin and
        # the measured width is about 10% short of the shown one (GER3 list wrapped where one line was estimated)
        iTextW = self.textWidth(sText) * 11 / 10
        if bSmall:
            iTextW = iTextW * 5 / 6
        return iTextW / max(1, iWidth - 20) + 1

    # HHG: a single-line text of the goal box as in the user's RFC screen: label in the game font, placed relative to
    # the goal panel (x, y given as screen positions)
    def rowLabel(self, screen, szPanel, iPanelX, iPanelY, sText, iTextX, iTextY, iHelp=-1):
        # HHG: one line of text at (iTextX, iTextY = top of the line) as a multi-line text box - the same widget type as
        # the text block, so every line of the box starts at the same left edge and line position (a label had a
        # different inset); szPanel / iPanelX / iPanelY are kept for the callers
        screen.addMultilineText(
            self.getNextWidgetName(), sText, iTextX, iTextY, self.textWidth(sText) + 24, self.H_GOAL_LINE + 4,
            WidgetTypes.WIDGET_GENERAL, (iHelp >= 0 and HEADING_HELP) or -1, iHelp, CvUtil.FONT_LEFT_JUSTIFY,
        )

    # HHG: width of a text as shown, without its <color>/<font>/<link> tags (they would count as characters)
    def textWidth(self, sText):
        return CyInterface().determineWidth(re.sub(u"<[^>]*>", u"", sText))

    def drawGoalButtons(self, screen, lButtons, sLabel, iRowX, iRowY, iRowW, szPanel, iPanelX, iPanelY, iLabelY,
                        szSlotSymbol=u"", lGroupX=None):
        # one row of big icons as in RFC: done normal, working pulsing, the rest greyed out; a label (e.g. "Kolonien")
        # in front, on the line of the turns left; an entry with sState "sep" draws a small separator between the icon
        # groups (a chain such as state religion >> tech >> religion); returns the x after the last icon
        iListX = iRowX
        if sLabel:
            self.rowLabel(screen, szPanel, iPanelX, iPanelY, sLabel, iRowX, iLabelY)
            iListX += self.textWidth(sLabel) + 12
        lGroups = [[]]
        lGaps = []
        for tButton in lButtons:
            if tButton[4] == "sep":
                lGroups.append([])
                lGaps.append(tButton[0] == "gap")
            else:
                lGroups[-1].append(tButton)
        iRight = iRowX + iRowW
        for iGroup in range(len(lGroups)):
            lGroup = lGroups[iGroup]
            if lGroupX and iGroup < len(lGroupX):
                iListX = lGroupX[iGroup]  # HHG: column layout (POR1) - each group at its column
            elif iGroup > 0 and lGaps[iGroup - 1]:
                iListX += 16
            elif iGroup > 0:
                self.rowLabel(screen, szPanel, iPanelX, iPanelY, self.GOAL_CHAIN_SEP, iListX, iLabelY)
                iListX += self.W_GOAL_CHAIN_SEP
            if not lGroup:
                continue
            iListW = min(len(lGroup) * self.W_GOAL_BUTTON_STEP + 8, iRight - iListX)
            szList = self.getNextWidgetName()
            screen.addMultiListControlGFC(
                szList, u"", iListX, iRowY + 2, iListW, self.H_GOAL_ROW - 2, 1,
                self.GOAL_BUTTON_SIZE, self.GOAL_BUTTON_SIZE, TableStyles.TABLE_STYLE_STANDARD,
            )
            for i in range(len(lGroup)):
                szArt, eWidget, iData1, iData2, sState = lGroup[i]
                screen.appendMultiListButton(szList, szArt, 0, eWidget, iData1, iData2, False)
            for i in range(len(lGroup)):
                szArt, eWidget, iData1, iData2, sState = lGroup[i]
                if sState == "working":
                    screen.enableMultiListPulse(szList, True, 0, i)
                elif sState in ("missing", "pending"):
                    screen.disableMultiListButton(szList, 0, i, szArt)
                    # HHG: a symbol centred on the empty slot (cells: 4 px border, step W_GOAL_BUTTON_STEP)
                    if szSlotSymbol and sState == "missing":
                        iCellX = iListX + 4 + i * self.W_GOAL_BUTTON_STEP + self.GOAL_BUTTON_SIZE / 2
                        iCellY = iRowY + 2 + 2 + self.GOAL_BUTTON_SIZE / 2
                        screen.setLabel(
                            self.getNextWidgetName(), "Background", szSlotSymbol, CvUtil.FONT_CENTER_JUSTIFY,
                            iCellX, iCellY - self.H_GOAL_LINE / 2, -0.3, FontTypes.GAME_FONT,
                            WidgetTypes.WIDGET_GENERAL, -1, -1,
                        )
            iListX += iListW
        return iListX

    # HHG (notes row 206): city icon + small bar per city in one row; the missing cities as greyed icons after the last
    # bar, at the normal icon spacing; the bars share the room left after all icons (at most W_GOAL_BAR2 each)
    def drawCityBars(self, screen, lEntries, iRowX, iRowY, iRight, szPanel, iPanelX, iPanelY):
        szArt = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_CITYSELECTION").getPath()
        iLabelY = iRowY + (self.H_GOAL_ROW - self.H_GOAL_LINE) / 2
        lCities = [t for t in lEntries if t[0] is not None]
        iMissing = len(lEntries) - len(lCities)
        iIconsW = len(lEntries) * (self.W_GOAL_BUTTON_STEP + 8)
        iBarW = 0
        if lCities:
            iBarW = min(self.W_GOAL_BAR2, (iRight - iRowX - iIconsW - 12 * len(lCities)) / len(lCities))
        x = iRowX
        iBarY = iRowY + (self.H_GOAL_ROW - self.H_GOAL_BAR) / 2
        for tPlot, iValue, iTarget, iRate in lCities:
            self.lCityJumps.append(tPlot)
            lButton = [(szArt, WidgetTypes.WIDGET_GENERAL, CITY_JUMP, len(self.lCityJumps) - 1, "done")]
            x = self.drawGoalButtons(screen, lButton, u"", x, iRowY, iRight - x, szPanel, iPanelX, iPanelY, iLabelY)
            x += 4
            self.drawProgressBars(screen, [(iValue, iTarget, u"", iRate, u"")], x, x + iBarW + 16, iBarY)
            x += iBarW + 8
        if iMissing > 0:
            lButtons = [(szArt, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")] * iMissing
            self.drawGoalButtons(screen, lButtons, u"", x, iRowY, iRight - x, szPanel, iPanelX, iPanelY, iLabelY)

    # HHG: a chain of conditions as icons (user 2026-12-11, GER2 test): each entry (art, widget, data, state)
    def addChain(self, iGoal, lEntries):
        for i in range(len(lEntries)):
            if i > 0:
                self.addButton(iGoal, None, WidgetTypes.WIDGET_GENERAL, -1, -1, "sep")
            szArt, eWidget, iData, sState = lEntries[i]
            self.addButton(iGoal, szArt, eWidget, iData, -1, sState)

    def getReligionChainEntry(self, iReligion, bGoal):
        # bGoal False = a state religion precondition: normal if it is the state religion, greyed otherwise;
        # bGoal True = the religion to found: "not founded" button until founded, then normal if the goal is won
        # (founded by the player), greyed if founded by someone else
        info = gc.getReligionInfo(iReligion)
        eWidget = WidgetTypes.WIDGET_PEDIA_JUMP_TO_RELIGION
        if not bGoal:
            if gc.getPlayer(self.iActivePlayer).getStateReligion() == iReligion:
                return (info.getButton(), eWidget, iReligion, "done")
            return (info.getButton(), eWidget, iReligion, "missing")
        if not gc.getGame().isReligionFounded(iReligion):
            return (info.getButtonDisabled(), eWidget, iReligion, "open")
        pHolyCity = gc.getGame().getHolyCity(iReligion)
        if not pHolyCity.isNone() and pHolyCity.getOriginalOwner() == self.iActivePlayer:
            return (info.getButton(), eWidget, iReligion, "done")
        return (info.getButton(), eWidget, iReligion, "missing")

    def getTechChainEntry(self, iTech):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        if gc.getTeam(pPlayer.getTeam()).isHasTech(iTech):
            sState = "done"
        elif pPlayer.getCurrentResearch() == iTech:
            sState = "working"
        else:
            sState = "missing"
        return (gc.getTechInfo(iTech).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iTech, sState)

    # HHG - end

    # HHG - start: goal display helpers (Victory screen rework 2026-12-07). Display only: the goal checks in Victory.py
    # are untouched. Every goal panel shows its text on the left and, in a column on the right, bars, buttons and a
    # "show on map" link; the per-civ functions below fill self.dExtras[iGoal] through these helpers.
    def newExtras(self):
        # bars [(value, target, label)], segbars [([(r, g, b, percent)], label)], buttons, rowlabel (text before
        # the icons), list (the coloured province list), provinces / plots for the map
        return {"bars": [], "segbars": [], "buttons": [], "rowlabel": u"", "list": u"", "provinces": [], "plots": [],
                "sharebars": [], "cityview": None, "grid": [], "provlists": [], "provcolumns": [], "toplines": [],
                "turnsoverride": -1, "citybars": []}

    def resetExtras(self):
        self.dExtras = {0: self.newExtras(), 1: self.newExtras(), 2: self.newExtras()}
        self.dProvUnexplored = {}  # HHG: province -> unexplored, recomputed each time the screen is built

    def addBar(self, iGoal, iValue, iTarget, sLabel, iRate=None, sIcon=u""):
        # iRate: gain per turn of a counter that grows every turn (research bar style: next turn's gain as a lighter
        # segment, turns needed at this rate in the text); None for counters that grow by events
        # sIcon (user 2026-12-11): the game icon of the measure after both values; an empty label = no label
        self.dExtras[iGoal]["bars"].append((iValue, iTarget, sLabel, iRate, sIcon))

    # HHG (notes row 206): a city icon with a small bar after it, in one row; tPlot None = a missing city (greyed icon)
    def addCityBar(self, iGoal, tPlot, iValue, iTarget, iRate):
        self.dExtras[iGoal]["citybars"].append((tPlot, iValue, iTarget, iRate))

    # HHG: culture a city gains next turn, as CvCity::doCulture (the owner's culture modifier above 4 culture)
    def getCityCultureGain(self, pCity):
        iRate = pCity.getCommerceRateTimes100(CommerceTypes.COMMERCE_CULTURE)
        if pCity.getCommerceRate(CommerceTypes.COMMERCE_CULTURE) > 4:
            pOwner = gc.getPlayer(pCity.getOwner())
            civ = civilization(pCity.getOwner())
            if pOwner.isHuman():
                tModifier = civ.human.modifiers.get(Modifier.GROWTH)
            else:
                tModifier = civ.ai.modifiers.get(Modifier.GROWTH)
            if tModifier:
                iRate = iRate * tModifier[1] / 100
        return iRate / 100

    def addButton(self, iGoal, szArt, eWidget, iData1, iData2, sState):
        # sState: "done" normal, "working" pulsing, "open" normal, "missing" greyed out
        self.dExtras[iGoal]["buttons"].append((szArt, eWidget, iData1, iData2, sState))

    def colored(self, sText, sRGB):
        return u"<color=%s>%s</color>" % (sRGB, sText)

    def provinceName(self, iProv):
        return text("TXT_KEY_PROVINCE_NAME_%i" % iProv)

    def countSeenCities(self, iOwner, iProv):
        # only the cities the player has seen count on this screen: unexplored cities are not revealed
        iTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        iCount = 0
        for city in cities.owner(iOwner).province(iProv).entities():
            # HHG (user 2026-12-19): the tile, not the city - a city that changed owner under fog is a new city the
            # team has not "seen", although the map shows the tile with its city and the new border
            if iOwner == self.iActivePlayer or city.plot().isRevealed(iTeam, False):
                iCount += 1
        return iCount

    def getProvinceTotalCities(self, iProv):
        iAll = 0
        for i in range(gc.getMAX_PLAYERS()):
            if gc.getPlayer(i).isAlive():
                iAll += self.countSeenCities(i, iProv)
        return iAll

    def getProvinceState(self, iProv):
        # held = what the goal checks (ProvinceStatus.CONQUER or better); vassal cities count as foreign
        pPlayer = gc.getPlayer(self.iActivePlayer)
        if pPlayer.getProvinceCurrentState(iProv) >= ProvinceStatus.CONQUER:
            return STATE_HELD
        if pPlayer.getProvinceCityCount(iProv) > 0:
            return STATE_PART
        if self.getProvinceTotalCities(iProv) > 0:
            return STATE_FOREIGN
        return self.getNoCityState(iProv)

    # HHG (user 2026-12-19): a province without a known city - grey when every land tile (no peak) was revealed, so it
    # is really empty (settle), white while a tile is unrevealed (a city may hide there: explore)
    # HHG (POR1, user 2026-12-22): a tile of the province you have seen where you could found a city now (the game's
    # founding rule: land, no peak, distance to other cities, not inside another civ's borders)
    def hasFreeCitySpot(self, iProv):
        self.isProvinceUnexplored(iProv)  # builds the land tile lists
        pPlayer = gc.getPlayer(self.iActivePlayer)
        iTeam = pPlayer.getTeam()
        pMap = gc.getMap()
        for x, y in self.dProvLandPlots.get(iProv, []):
            if pMap.plot(x, y).isRevealed(iTeam, False) and pPlayer.canFound(x, y):
                return True
        return False

    def getNoCityState(self, iProv):
        if self.isProvinceUnexplored(iProv):
            return STATE_UNKNOWN
        return STATE_EMPTY

    def isProvinceUnexplored(self, iProv):
        if self.dProvUnexplored.has_key(iProv):
            return self.dProvUnexplored[iProv]
        if not hasattr(self, "dProvLandPlots"):
            # the land tiles of every province, once per screen object (the map never changes)
            self.dProvLandPlots = {}
            pMap = gc.getMap()
            for i in range(pMap.numPlots()):
                pPlot = pMap.plotByIndex(i)
                if pPlot.isWater() or pPlot.isPeak():
                    continue
                iP = pPlot.getProvinceID()
                if iP >= 0:
                    self.dProvLandPlots.setdefault(iP, []).append((pPlot.getX(), pPlot.getY()))
        iTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        pMap = gc.getMap()
        bUnexplored = False
        for x, y in self.dProvLandPlots.get(iProv, []):
            if not pMap.plot(x, y).isRevealed(iTeam, False):
                bUnexplored = True
                break
        self.dProvUnexplored[iProv] = bUnexplored
        return bUnexplored

    def getProvinceListString(self, iGoal, sLabel, lEntries, bColumn=False):
        # lEntries: [(iProv, iState)]; one coloured list for the list line, the same colours on the map
        # HHG (POR1, user 2026-12-22): bColumn - the list goes under its own group of city slots, without a label
        if bColumn:
            lNames = []
            for iProv, iState in lEntries:
                lNames.append((iProv, self.colored(self.provinceName(iProv), STATE_RGB[iState])))
                self.dExtras[iGoal]["provinces"].append((iProv, STATE_MAP_COLOR[iState]))
            self.dExtras[iGoal]["provcolumns"].append(lNames)
            return u""
        if not sLabel:
            sLabel = text("TXT_KEY_UHV_PROVINCES")  # HHG: "Provinzen:" in front of a plain province list
        # (user 2026-12-11) every province name is its own click target: the map centres on the province
        lNames = []
        for iProv, iState in lEntries:
            lNames.append((iProv, self.colored(self.provinceName(iProv), STATE_RGB[iState])))
            self.dExtras[iGoal]["provinces"].append((iProv, STATE_MAP_COLOR[iState]))
        self.dExtras[iGoal]["provlists"].append((sLabel + u":", lNames))
        return u""

    # control named provinces (with a bar when the goal needs N of them)
    def getProvinceString(self, tProvsToCheck, iGoal, iTarget=0):
        lEntries = []
        iHeld = 0
        for iProv in tProvsToCheck:
            iState = self.getProvinceState(iProv)
            if iState == STATE_HELD:
                iHeld += 1
            lEntries.append((iProv, iState))
        if iTarget > 0:
            self.addBar(iGoal, iHeld, iTarget, text("TXT_KEY_UHV_PROVINCES"))
        return self.getProvinceListString(iGoal, None, lEntries)

    # N own cities in named provinces: the city slots, the provinces coloured as for province control
    def getCityProvinceString(self, tProvsToCheck, iGoal, iTarget, iCount=-1, sLabel=None, bColumn=False, bFounding=False):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        lEntries = []
        iOwn = 0
        for iProv in tProvsToCheck:
            iCities = pPlayer.getProvinceCityCount(iProv)
            iOwn += iCities
            # HHG (POR1, user 2026-12-22): a founding goal - green your city there, grey a free spot you can see, white
            # not fully explored, red no free spot now (only by conquering and razing)
            if bFounding:
                if iCities > 0:
                    lEntries.append((iProv, STATE_HELD))
                elif self.hasFreeCitySpot(iProv):
                    lEntries.append((iProv, STATE_EMPTY))
                elif self.isProvinceUnexplored(iProv):
                    lEntries.append((iProv, STATE_UNKNOWN))
                else:
                    lEntries.append((iProv, STATE_FOREIGN))
                continue
            # HHG (user 2026-12-18): colours as for province control - green only when every known city there is
            # yours, yellow when shared with another civ (was: green as soon as one city was yours)
            iKnown = self.getProvinceTotalCities(iProv)
            if iCities > 0 and iKnown <= iCities:
                lEntries.append((iProv, STATE_HELD))
            elif iCities > 0:
                lEntries.append((iProv, STATE_PART))
            elif iKnown > 0:
                lEntries.append((iProv, STATE_FOREIGN))
            else:
                lEntries.append((iProv, self.getNoCityState(iProv)))
        if iCount < 0:
            iCount = iOwn
        # HHG (goal kind 3, user 2026-12-11): one city icon per required city - normal for every one you have,
        # greyed for the missing ones (more than 15: a bar); a second group in the same goal follows after a gap
        if iTarget > 15:
            self.addBar(iGoal, iCount, iTarget, sLabel or text("TXT_KEY_UHV_BAR_CITIES"))
        else:
            if self.dExtras[iGoal]["buttons"]:
                self.addButton(iGoal, "gap", WidgetTypes.WIDGET_GENERAL, -1, -1, "sep")
            szCity = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_CITYSELECTION").getPath()
            # HHG (user 2026-12-18): the slots are linked to real cities - your cities first (normal, a click opens the
            # city screen), then the known foreign cities still to take (pulsing, a click centres the map), the rest
            # greyed without a click; both groups in the order of the province list
            iTeam = pPlayer.getTeam()
            lOwnPlots = []
            lForeignPlots = []
            for iProv in tProvsToCheck:
                lOwn = []
                lForeign = []
                for i in range(gc.getMAX_PLAYERS()):
                    if not gc.getPlayer(i).isAlive():
                        continue
                    for city in cities.owner(i).province(iProv).entities():
                        if i == self.iActivePlayer:
                            lOwn.append((city.getX(), city.getY(), city.getID()))
                        elif city.plot().isRevealed(iTeam, False):  # HHG (user 2026-12-19): tile known, as countSeenCities
                            lForeign.append((city.getX(), city.getY()))
                lOwn.sort()
                lForeign.sort()
                lOwnPlots.extend(lOwn)
                lForeignPlots.extend(lForeign)
            iDone = min(iCount, iTarget)
            for i in range(iDone):
                if i < len(lOwnPlots):
                    # HHG: the F1 city widget - its tooltip (city details + province, DLL) and its click (city screen)
                    self.addButton(iGoal, szCity, WidgetTypes.WIDGET_ZOOM_CITY, self.iActivePlayer, lOwnPlots[i][2], "done")
                else:
                    self.addButton(iGoal, szCity, WidgetTypes.WIDGET_GENERAL, -1, -1, "done")
            iFree = iTarget - iDone
            if bFounding:
                lForeignPlots = []  # HHG (POR1): conquests do not count - the missing foundings are greyed, no pulsing
            for i in range(min(iFree, len(lForeignPlots))):
                self.lCityJumps.append(lForeignPlots[i])
                self.addButton(iGoal, szCity, WidgetTypes.WIDGET_GENERAL, CITY_JUMP, len(self.lCityJumps) - 1, "working")
            for i in range(iFree - min(iFree, len(lForeignPlots))):
                self.addButton(iGoal, szCity, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")
        return self.getProvinceListString(iGoal, sLabel, lEntries, bColumn)

    # a civ must not be in named provinces (green free, red occupied)
    def getNotCivProvinceString(self, iEnemy, sEnemyString, tProvsToCheck, iGoal):
        pEnemy = gc.getPlayer(iEnemy)
        lEntries = []
        for iProv in tProvsToCheck:
            if pEnemy.isAlive() and self.countSeenCities(iEnemy, iProv) > 0:
                lEntries.append((iProv, STATE_FOREIGN))
            else:
                lEntries.append((iProv, STATE_HELD))
        sLabel = nameText(sEnemyString) + " " + text("TXT_KEY_UHV_NOT_PRESENT")
        return self.getProvinceListString(iGoal, sLabel, lEntries)

    # a named city as one icon (jumps to the city when it is yours, greyed out otherwise)
    def addCityButton(self, iGoal, tPlot):
        x, y = tPlot
        szArt = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_CITYSELECTION").getPath()
        pPlot = gc.getMap().plot(x, y)
        # HHG: a click centres the map on the city tile (own and foreign cities); unexplored tile: no jump
        if not pPlot.isRevealed(gc.getPlayer(self.iActivePlayer).getTeam(), False):
            self.addButton(iGoal, szArt, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")
            return
        self.lCityJumps.append((x, y))
        if pPlot.isCity() and pPlot.getPlotCity().getOwner() == self.iActivePlayer:
            sState = "done"
        else:
            sState = "missing"
        self.addButton(iGoal, szArt, WidgetTypes.WIDGET_GENERAL, CITY_JUMP, len(self.lCityJumps) - 1, sState)

    # HHG - start (user 2026-12-11): goal kinds 4 and 6
    def addCityTable(self, iGoal, lCities1, sRGB1, lCities2, sRGB2, tProvs=()):
        # kind 4 (user 2026-12-11: as the SPN1 table): group 1 then group 2 in the city-screen table, each group in a
        # fixed order (the provinces in the region's order, west to east inside); owner civ button + coloured name
        lProvs = list(tProvs)

        def key(city):
            iProv = city.getProvinceID()
            iIndex = len(lProvs)
            if iProv in lProvs:
                iIndex = lProvs.index(iProv)
            return (iIndex, city.getX(), city.getY())

        lGrid = self.dExtras[iGoal]["grid"]
        for lCities, sRGB in ((lCities1, sRGB1), (lCities2, sRGB2)):
            lSorted = [(key(city), city) for city in lCities]
            lSorted.sort()
            for tEntry in lSorted:
                city = tEntry[1]
                self.lCityJumps.append((city.getX(), city.getY()))
                szOwner = str(gc.getCivilizationInfo(gc.getPlayer(city.getOwner()).getCivilizationType()).getButton())
                lGrid.append((self.colored(city.getName(), sRGB), len(self.lCityJumps) - 1, szOwner))

    def setUntilStart(self, iGoal, iStartYear):
        # a goal with a start year, before that year: the counter counts to it and the first row says so; True then
        if turn() >= year(iStartYear):
            return False
        self.dExtras[iGoal]["turnsoverride"] = year(iStartYear) - turn()
        self.dExtras[iGoal]["toplines"].append(text("TXT_KEY_UHV_UNTIL_START", text("TXT_KEY_TIME_AD", iStartYear)))
        return True

    def setCityView(self, iGoal, tPlot):
        # kind 6 / 7: a 3D view of one named city in the goal box
        self.dExtras[iGoal]["cityview"] = tuple(tPlot)

    def getOwnerLine(self, tPlot):
        # "Besitzer: X" - you green, others red; unknown while the tile is unexplored or the owner not met; none
        sOwner = self.getKnownCityOwner(tPlot)
        if sOwner is None:
            return text("TXT_KEY_UHV_OWNER", text("TXT_KEY_UNKNOWN"))
        if not sOwner:
            return text("TXT_KEY_UHV_OWNER", text("TXT_KEY_UHV_OWNER_NONE"))
        iOwner = gc.getMap().plot(tPlot[0], tPlot[1]).getPlotCity().getOwner()
        return text("TXT_KEY_UHV_OWNER", self.determineColor(iOwner == self.iActivePlayer, sOwner))

    def addColonyChain(self, iGoal):
        # kind 12 (VEN3): Atlantic Access >> one icon per colony still free (built normal, in production pulsing,
        # buildable normal, otherwise greyed)
        pPlayer = gc.getPlayer(self.iActivePlayer)
        pTeam = gc.getTeam(pPlayer.getTeam())
        bAccess = pPlayer.countCultBorderBonuses(Bonus.ACCESS) > 0
        self.addButton(
            iGoal, gc.getBonusInfo(Bonus.ACCESS).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, Bonus.ACCESS, -1,
            (bAccess and "done") or "missing",
        )
        self.addButton(iGoal, None, WidgetTypes.WIDGET_GENERAL, -1, -1, "sep")
        for iColony in Colony:
            if iColony == Colony.VINLAND:
                continue
            info = gc.getProjectInfo(iColony)
            if pTeam.getProjectCount(iColony) > 0:
                sState = "done"
            elif gc.getGame().isProjectMaxedOut(iColony, 0):
                continue
            else:
                sState = "missing"
                for city in cities.owner(self.iActivePlayer).entities():
                    if city.isProductionProject() and city.getProductionProject() == iColony:
                        sState = "working"
                        break
                    if city.canCreate(iColony, False, False):
                        sState = "open"
            self.addButton(iGoal, info.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT, iColony, -1, sState)

    def drawCityViewRow(self, screen, d, dExtras, szPanel, iX, iBoxY, x0, y0, iRight):
        # kind 6 / 7 in column 2: the 3D view of the city (an empty frame while the tile is unexplored), alternatives
        # of an "or" goal after "oder", then the lines (owner, rankings) beside it, centred on the view
        W_VIEW = 100  # (user 2026-12-11: smaller, 20 px air above and below in the 114 px box)
        H_VIEW = 74
        iCentre = y0 + H_VIEW / 2
        iLabelY = iCentre - self.H_GOAL_LINE / 2
        rx = x0
        x, y = dExtras["cityview"]
        pPlot = gc.getMap().plot(x, y)
        # (user 2026-12-11) the picture once the tile has ever been revealed (also under fog); the empty frame only
        # while the tile was never revealed
        iTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        if pPlot.isRevealed(iTeam, False):
            self.lCityJumps.append((x, y))
            iDistance = 200
            if pPlot.isCity():
                iDistance = min(350, 200 + pPlot.getPlotCity().getPopulation() * 5)
            screen.addPlotGraphicGFC(
                self.getNextWidgetName(), rx, y0, W_VIEW, H_VIEW, pPlot, iDistance, False,
                WidgetTypes.WIDGET_GENERAL, CITY_JUMP, len(self.lCityJumps) - 1,
            )
        else:
            screen.addPanel(self.getNextWidgetName(), u"", u"", False, False, rx, y0, W_VIEW, H_VIEW, PanelStyles.PANEL_STYLE_IN)
        rx += W_VIEW + 16
        if dExtras["buttons"]:
            sOr = text("TXT_KEY_OR").strip()
            self.rowLabel(screen, szPanel, iX, iBoxY, sOr, rx, iLabelY)
            rx += self.textWidth(sOr) + 12
            rx = self.drawGoalButtons(
                screen, dExtras["buttons"], u"", rx, iCentre - self.H_GOAL_ROW / 2, iRight - rx, szPanel, iX, iBoxY, iLabelY
            ) + 16
        lLines = d["other"]
        if lLines:
            iTextY = iCentre - len(lLines) * self.H_GOAL_LINE / 2
            lRankCols = self.getRankingColumns([sLine.split(u"\t") for sLine in lLines if u"\t" in sLine])
            for i in range(len(lLines)):
                if u"\t" in lLines[i]:
                    self.drawRankingParts(
                        screen, szPanel, iX, iBoxY, lLines[i].split(u"\t"), rx, iTextY + i * self.H_GOAL_LINE, lRankCols
                    )
                else:
                    self.rowLabel(screen, szPanel, iX, iBoxY, lLines[i], rx, iTextY + i * self.H_GOAL_LINE)

    # HHG - end

    # HHG PROBE - end

    # HHG - start: goal kind 5 (user 2026-12-11): every seen city of the area in a table (city name with the symbols of
    # its religions; green when it fulfils the goal - bOnly: the religion and no other one -, red otherwise; click
    # jumps to the city), in a fixed order - the provinces in the region's order, west to east inside a province; every
    # city keeps its cell; unseen cities are not listed
    def addReligionCityTable(self, iGoal, tProvs, iReligion, bOnly):
        iTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        lGrid = self.dExtras[iGoal]["grid"]
        for iProv in tProvs:
            lCities = []
            for i in range(gc.getMAX_PLAYERS()):
                if not gc.getPlayer(i).isAlive():
                    continue
                for city in cities.owner(i).province(iProv).entities():
                    if i != self.iActivePlayer and not city.isRevealed(iTeam, False):
                        continue
                    lCities.append((city.getX(), city.getY(), city))
            lCities.sort()
            for tEntry in lCities:
                city = tEntry[2]
                bDone = city.isHasReligion(iReligion) and (not bOnly or city.getReligionCount() == 1)
                sSymbols = u""
                for iLoop in range(gc.getNumReligionInfos()):
                    if city.isHasReligion(iLoop):
                        sSymbols += u"%c" % gc.getReligionInfo(iLoop).getChar()
                sText = self.colored(city.getName(), (bDone and STATE_RGB[STATE_HELD]) or STATE_RGB[STATE_FOREIGN])
                if sSymbols:
                    sText += u" " + sSymbols
                self.lCityJumps.append((city.getX(), city.getY()))
                # the owner's civ button in the cell (user 2026-12-11: own vs. foreign cities); the icon is a char *
                szOwner = str(gc.getCivilizationInfo(gc.getPlayer(city.getOwner()).getCivilizationType()).getButton())
                lGrid.append((sText, len(self.lCityJumps) - 1, szOwner))
        return u""

    def drawCityGrid(self, screen, lGrid, iX, iY, iW, iH):
        # (user 2026-12-11) a table as the city screen's building list (Table_City_Style: alternating row colours),
        # no header, grid lines; at most 4 rows filled top-down, columns left to right (up to 5); more than 20 cities:
        # more rows, still top-down, and the table's own vertical scroll bar
        W_CELL = 156
        iCount = len(lGrid)
        iCols = min(5, max(1, (iCount + 3) / 4))
        iRows = (iCount + iCols - 1) / iCols
        if iCount <= 20:
            iRows = min(4, iCount)
            iCols = (iCount + iRows - 1) / iRows
        szTable = self.getNextWidgetName()
        screen.addTableControlGFC(
            szTable, iCols, iX, iY, min(iW, iCols * W_CELL + 4), iH, False, True, 20, 20, TableStyles.TABLE_STYLE_STANDARD
        )
        screen.setStyle(szTable, "Table_City_Style")
        for iCol in range(iCols):
            screen.setTableColumnHeader(szTable, iCol, "", W_CELL)
        for iRow in range(iRows):
            screen.appendTableRow(szTable)
        for i in range(iCount):
            sText, iJump, szIcon = lGrid[i]
            screen.setTableText(
                szTable, i / iRows, i % iRows, sText, szIcon, WidgetTypes.WIDGET_GENERAL, CITY_JUMP, iJump,  # icon: char *
                CvUtil.FONT_LEFT_JUSTIFY,
            )

    # HHG - end

    def addCountSlots(self, iGoal, szArt, eWidget, iData, iHave, iRequired, iWorking=0):
        iDone = min(iHave, iRequired)
        for i in range(iDone):
            self.addButton(iGoal, szArt, eWidget, iData, -1, "done")
        iWork = min(iWorking, iRequired - iDone)
        for i in range(iWork):
            self.addButton(iGoal, szArt, eWidget, iData, -1, "working")
        for i in range(iRequired - iDone - iWork):
            self.addButton(iGoal, szArt, eWidget, iData, -1, "missing")

    # the tech as one icon: pulsing while researched, greyed out otherwise
    def addTechButton(self, iGoal, iTech):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        if gc.getTeam(pPlayer.getTeam()).isHasTech(iTech):
            sState = "done"
        elif pPlayer.getCurrentResearch() == iTech:
            sState = "working"
        else:
            sState = "missing"
        self.addButton(iGoal, gc.getTechInfo(iTech).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_TECH, iTech, -1, sState)

    # as RFC: of the techs still missing for something, the most expensive one as one icon
    def addMissingTechButton(self, iGoal, lTechs):
        pTeam = gc.getTeam(gc.getPlayer(self.iActivePlayer).getTeam())
        iBest = -1
        iBestCost = -1
        for iTech in lTechs:
            if iTech >= 0 and not pTeam.isHasTech(iTech):
                iCost = gc.getTechInfo(iTech).getResearchCost()
                if iCost > iBestCost:
                    iBest = iTech
                    iBestCost = iCost
        if iBest < 0:
            return False
        self.addTechButton(iGoal, iBest)
        return True

    # buildings as in RFC: one icon per required copy (built normal, in production pulsing, buildable greyed out);
    # while it cannot be built, the rest is the one tech icon still missing for it
    def addBuildingSlots(self, iGoal, iBuilding, iRequired, iHave=-1):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        if iHave < 0:
            iHave = pPlayer.countNumBuildings(iBuilding)
        iWorking = 0
        bCanBuild = False
        for city in cities.owner(self.iActivePlayer).entities():
            if city.isProductionBuilding() and city.getProductionBuilding() == iBuilding:
                iWorking += 1
            if city.canConstruct(iBuilding, False, False, False):
                bCanBuild = True
        info = gc.getBuildingInfo(iBuilding)
        eWidget = WidgetTypes.WIDGET_PEDIA_JUMP_TO_BUILDING
        iDone = min(iHave, iRequired)
        iWork = min(iWorking, iRequired - iDone)
        for i in range(iDone):
            self.addButton(iGoal, info.getButton(), eWidget, iBuilding, -1, "done")
        for i in range(iWork):
            self.addButton(iGoal, info.getButton(), eWidget, iBuilding, -1, "working")
        iRest = iRequired - iDone - iWork
        if iRest > 0 and not bCanBuild:
            lTechs = []
            for iTech in range(gc.getNumTechInfos()):
                if isTechRequiredForBuilding(iTech, iBuilding):
                    lTechs.append(iTech)
            if self.addMissingTechButton(iGoal, lTechs):
                return ""
        for i in range(iRest):
            self.addButton(iGoal, info.getButton(), eWidget, iBuilding, -1, "missing")
        return ""

    # a project as one icon: built normal, in production pulsing, buildable greyed out, else its missing tech
    def addProjectButton(self, iGoal, iProject):
        pTeam = gc.getTeam(gc.getPlayer(self.iActivePlayer).getTeam())
        info = gc.getProjectInfo(iProject)
        eWidget = WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT
        if pTeam.getProjectCount(iProject) > 0:
            self.addButton(iGoal, info.getButton(), eWidget, iProject, -1, "done")
            return ""
        bWorking = False
        bCanCreate = False
        for city in cities.owner(self.iActivePlayer).entities():
            if city.isProductionProject() and city.getProductionProject() == iProject:
                bWorking = True
            if city.canCreate(iProject, False, False):
                bCanCreate = True
        if bWorking:
            self.addButton(iGoal, info.getButton(), eWidget, iProject, -1, "working")
        elif bCanCreate or not self.addMissingTechButton(iGoal, [info.getTechPrereq()]):
            self.addButton(iGoal, info.getButton(), eWidget, iProject, -1, "missing")
        return ""

    def addColonySlots(self, iGoal, iRequired):
        # the colonies built so far (Vinland only for Norway), then empty slots up to the required number
        pPlayer = gc.getPlayer(self.iActivePlayer)
        pTeam = gc.getTeam(pPlayer.getTeam())
        iBuilt = 0
        lOpen = []  # HHG: colonies not built yet that can still be built (not taken by another civ)
        for iColony in Colony:
            if iColony == Colony.VINLAND and self.iActivePlayer != Civ.NORWAY:
                continue
            if pTeam.getProjectCount(iColony) > 0:
                info = gc.getProjectInfo(iColony)
                self.addButton(iGoal, info.getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_PROJECT, iColony, -1, "done")
                iBuilt += 1
            elif not gc.getGame().isProjectMaxedOut(iColony, 0):
                lOpen.append(iColony)
        # HHG - start: the way to the next colonies - Atlantic Access (greyed while none in your borders), then the
        # cheapest missing colony tech while fewer open colonies are reachable by tech than still needed
        if iBuilt < iRequired:
            bAccess = pPlayer.countCultBorderBonuses(Bonus.ACCESS) > 0
            self.addButton(
                iGoal, gc.getBonusInfo(Bonus.ACCESS).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_BONUS, Bonus.ACCESS,
                -1, (bAccess and "done") or "missing",
            )
            iReachable = 0
            iBestTech = -1
            iBestCost = -1
            for iColony in lOpen:
                iTech = gc.getProjectInfo(iColony).getTechPrereq()
                if iTech < 0 or pTeam.isHasTech(iTech):
                    iReachable += 1
                else:
                    iCost = gc.getTechInfo(iTech).getResearchCost()
                    if iBestTech < 0 or iCost < iBestCost:
                        iBestTech = iTech
                        iBestCost = iCost
            if iReachable < iRequired - iBuilt and iBestTech >= 0:
                self.addTechButton(iGoal, iBestTech)
        # HHG - end
        szEmpty = ArtFileMgr.getInterfaceArtInfo("INTERFACE_BUTTONS_EMPTY").getPath()
        for i in range(iRequired - iBuilt):
            self.addButton(iGoal, szEmpty, WidgetTypes.WIDGET_GENERAL, -1, -1, "missing")
        self.dExtras[iGoal]["rowlabel"] = text("TXT_KEY_UHV_COLONIES")

    # HHG - start: share bar (user 2026-12-11, as the city screen's nationality bar): segments in the religion colours,
    # the goal religion's share with its symbol centred in the bar, every share in the hover, a label before the bar
    def addShareBar(self, iGoal, dShares, iReligion, sLabel, sSuffix=u""):
        lOthers = []
        for iKey in dShares.keys():
            if iKey != iReligion and dShares[iKey] > 0:
                lOthers.append((-dShares[iKey], iKey))
        lOthers.sort()
        lSegments = [RELIGION_RGB.get(iReligion, RELIGION_RGB[-1]) + (dShares.get(iReligion, 0),)]
        for iNeg, iKey in lOthers[:2]:
            lSegments.append(RELIGION_RGB.get(iKey, RELIGION_RGB[-1]) + (-iNeg,))
        iRest = 0
        for iNeg, iKey in lOthers[2:]:
            iRest -= iNeg
        if iRest > 0:
            lSegments.append(RELIGION_RGB[-1] + (iRest,))
        sText = u"%d%% %s%s" % (dShares.get(iReligion, 0), self.religionName(iReligion, False), sSuffix)
        lHelp = [sLabel]
        lAll = [(-dShares.get(iReligion, 0), iReligion)] + lOthers
        lAll.sort()
        for iNeg, iKey in lAll:
            lHelp.append(u"%s: %d%%" % (self.religionName(iKey), -iNeg))
        self.dExtras[iGoal]["sharebars"].append((lSegments, sLabel, sText, u"\n".join(lHelp)))

    def drawProgressBars(self, screen, lBars, iRowX, iRight, iLine1):
        # progress bars as the research bar of the main interface (user 2026-12-11): a label before the bar as in RFC
        # ("Staedte:"), the bar right after it, "value / target" centred in the bar; one bar at most W_GOAL_BAR wide,
        # several share the row (at most W_GOAL_BAR2 each)
        iLabelsW = 0
        lLabels = []
        for tBar in lBars:
            sLabel = tBar[2]
            if sLabel and not sLabel.endswith(u":"):
                sLabel += u":"
            lLabels.append(sLabel)
            if sLabel:
                iLabelsW += self.textWidth(sLabel) + 8
            iLabelsW += 16
        if len(lBars) == 1:
            iMaxW = self.W_GOAL_BAR
        else:
            iMaxW = self.W_GOAL_BAR2
        iBarW = min(iMaxW, (iRight - iRowX - iLabelsW) / len(lBars))
        iBarY = iLine1
        iLine1 = iLine1 + (self.H_GOAL_BAR - self.H_GOAL_LINE) / 2  # texts centred on the bars
        x = iRowX
        for i in range(len(lBars)):
            iValue, iTarget, iRate = lBars[i][0], lBars[i][1], lBars[i][3]
            sLabel = lLabels[i]
            if sLabel:
                screen.addMultilineText(
                    self.getNextWidgetName(), sLabel, x, iLine1, self.textWidth(sLabel) + 24, self.H_GOAL_LINE + 4,
                    WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY,
                )
                x += self.textWidth(sLabel) + 8
            szBar = self.getNextWidgetName()
            screen.addStackedBarGFC(
                szBar, x, iBarY, iBarW, self.H_GOAL_BAR, InfoBarTypes.NUM_INFOBAR_TYPES, WidgetTypes.WIDGET_GENERAL, -1, -1,
            )
            if iValue >= iTarget:
                screen.setStackedBarColors(szBar, InfoBarTypes.INFOBAR_STORED, gc.getInfoTypeForString("COLOR_GREEN"))
            else:
                screen.setStackedBarColors(szBar, InfoBarTypes.INFOBAR_STORED, gc.getInfoTypeForString("COLOR_RESEARCH_STORED"))
            screen.setStackedBarColors(szBar, InfoBarTypes.INFOBAR_RATE, gc.getInfoTypeForString("COLOR_RESEARCH_RATE"))
            for iSlot in (InfoBarTypes.INFOBAR_RATE_EXTRA, InfoBarTypes.INFOBAR_EMPTY):
                screen.setStackedBarColors(szBar, iSlot, gc.getInfoTypeForString("COLOR_EMPTY"))
            fPercent = 0.0
            if iTarget > 0:
                fPercent = min(1.0, float(max(0, iValue)) / iTarget)
            screen.setBarPercentage(szBar, InfoBarTypes.INFOBAR_STORED, fPercent)
            # as the research bar: the rate segment is the share of what is still missing
            fRate = 0.0
            sText = u"%d / %d" % (iValue, iTarget)  # plain values: the icon stands once before the bar
            if iRate is not None and iValue < iTarget:
                if iRate > 0:
                    fRate = min(1.0, float(iRate) / (iTarget - iValue))
                    iTurns = (iTarget - iValue + iRate - 1) / iRate
                    sText += u" " + text("INTERFACE_CITY_TURNS", iTurns)
                else:
                    # HHG (notes row 207): no progress - show the gain instead of a turn count
                    sText += u" " + text("TXT_KEY_UHV_BAR_PER_TURN", u"%+d" % iRate)
            if self.textWidth(sText) > iBarW - 8:
                sText = u"%d / %d" % (iValue, iTarget)  # HHG: a small bar (Morocco UHV2) keeps only the values
            screen.setBarPercentage(szBar, InfoBarTypes.INFOBAR_RATE, fRate)
            szText = self.getNextWidgetName()
            screen.addMultilineText(
                szText, sText, x, iLine1, iBarW, self.H_GOAL_LINE + 4,
                WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY,
            )
            screen.setHitTest(szText, HitTestTypes.HITTEST_NOHIT)
            x += iBarW + 16

    def religionName(self, iReligion, bSymbol=True):
        if iReligion < 0 or iReligion >= gc.getNumReligionInfos():
            return text("TXT_KEY_UHV_PAGAN")
        info = gc.getReligionInfo(iReligion)
        if not bSymbol:
            return info.getDescription()
        return u"%c %s" % (info.getChar(), info.getDescription())

    def drawShareBars(self, screen, lShareBars, iRowX, iRight, iLine1):
        # one row: label, bar, label, bar ...; the bars share the room left after the labels (at most W_GOAL_BAR2)
        iLabelsW = 0
        for tBar in lShareBars:
            if tBar[1]:
                iLabelsW += self.textWidth(tBar[1]) + 8
            iLabelsW += 16
        iBarW = min(self.W_GOAL_BAR2, (iRight - iRowX - iLabelsW) / max(1, len(lShareBars)))
        iBarY = iLine1
        iLine1 = iLine1 + (self.H_GOAL_BAR - self.H_GOAL_LINE) / 2  # texts centred on the bars
        x = iRowX
        for tBar in lShareBars:
            lSegments, sLabel, sText, sHelp = tBar
            if sLabel:
                screen.addMultilineText(
                    self.getNextWidgetName(), sLabel, x, iLine1, self.textWidth(sLabel) + 24, self.H_GOAL_LINE + 4,
                    WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_LEFT_JUSTIFY,
                )
                x += self.textWidth(sLabel) + 8
            Victory.lShareBarHelp.append(sHelp)
            szBar = self.getNextWidgetName()
            screen.addStackedBarGFC(
                szBar, x, iBarY, iBarW, self.H_GOAL_BAR, InfoBarTypes.NUM_INFOBAR_TYPES,
                WidgetTypes.WIDGET_GENERAL, SHARE_HELP, len(Victory.lShareBarHelp) - 1,
            )
            iRemainder = 100
            for iSlot in range(4):
                if iSlot < len(lSegments):
                    r, g, b, iPercent = lSegments[iSlot]
                    screen.setStackedBarColorsRGB(szBar, iSlot, r, g, b, 255)
                    if iRemainder <= 0:
                        screen.setBarPercentage(szBar, iSlot, 0.0)
                    else:
                        screen.setBarPercentage(szBar, iSlot, min(1.0, float(iPercent) / iRemainder))
                    iRemainder -= iPercent
                else:
                    screen.setStackedBarColors(szBar, iSlot, gc.getInfoTypeForString("COLOR_EMPTY"))
                    screen.setBarPercentage(szBar, iSlot, 0.0)
            szText = self.getNextWidgetName()
            screen.addMultilineText(
                szText, sText, x, iLine1, iBarW, self.H_GOAL_LINE + 4,
                WidgetTypes.WIDGET_GENERAL, -1, -1, CvUtil.FONT_CENTER_JUSTIFY,
            )
            screen.setHitTest(szText, HitTestTypes.HITTEST_NOHIT)  # the hover belongs to the bar below
            x += iBarW + 16

    # HHG - end

    # tech path: cheapest set of missing techs that unlocks all targets (used to pick the cheapest colony tech)
    def getTechPath(self, lTargets):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        pTeam = gc.getTeam(pPlayer.getTeam())
        dMemo = {}

        def techCost(iTech):
            return max(0, pTeam.getResearchCost(iTech) - pTeam.getResearchProgress(iTech))

        def setCost(lSet):
            iCost = 0
            for iTech in lSet:
                iCost += techCost(iTech)
            return iCost

        def need(iTech):
            if pTeam.isHasTech(iTech):
                return {}
            if dMemo.has_key(iTech):
                return dMemo[iTech]
            dMemo[iTech] = None
            if not pPlayer.canEverResearch(iTech):
                return None
            info = gc.getTechInfo(iTech)
            dResult = {iTech: 1}
            for i in range(gc.getNUM_AND_TECH_PREREQS()):
                iPrereq = info.getPrereqAndTechs(i)
                if iPrereq >= 0:
                    dPrereq = need(iPrereq)
                    if dPrereq is None:
                        return None
                    dResult.update(dPrereq)
            dBest = None
            bAnyOr = False
            for i in range(gc.getNUM_OR_TECH_PREREQS()):
                iPrereq = info.getPrereqOrTechs(i)
                if iPrereq >= 0:
                    bAnyOr = True
                    dPrereq = need(iPrereq)
                    if dPrereq is not None and (dBest is None or setCost(dPrereq.keys()) < setCost(dBest.keys())):
                        dBest = dPrereq
            if bAnyOr:
                if dBest is None:
                    return None
                dResult.update(dBest)
            dMemo[iTech] = dResult
            return dResult

        dAll = {}
        for iTarget in lTargets:
            dTarget = need(iTarget)
            if dTarget is None:
                return None
            dAll.update(dTarget)
        lNow = []
        for iTech in dAll.keys():
            if pPlayer.canResearch(iTech, False):
                lNow.append(iTech)
        lNow.sort()
        return (lNow, len(dAll), setCost(dAll.keys()))

    # classes 7 / 11: one ranking line in the RFCCW form - 1st with its value; if you are 1st the 2nd follows, else
    # you with your rank; equal values share a rank; unmet civs / unseen cities are "unknown"
    def getRankingString(self, sLabel, lEntries):
        # lEntries: [(sName, iValue, sValue, bMe, bKnown)], ranked by iValue, highest first
        if not lEntries:
            return ""
        lSorted = []
        for tEntry in lEntries:
            lSorted.append((-tEntry[1], not tEntry[3], tEntry))
        lSorted.sort()
        lRanked = []
        iRank = 0
        iLast = None
        for i in range(len(lSorted)):
            tEntry = lSorted[i][2]
            if iLast is None or tEntry[1] != iLast:
                iRank = i + 1
                iLast = tEntry[1]
            lRanked.append((iRank, tEntry))
        iMyIndex = -1
        for i in range(len(lRanked)):
            if lRanked[i][1][3]:
                iMyIndex = i


        def entryText(iRank, tEntry):
            # (user 2026-12-11) your own city / civ always in yellow, whatever its rank (where you are, not how well
            # you do); a goal city you no longer own in red
            sName, iValue, sValue, bMe, bKnown = tEntry[:5]
            if not bKnown and not bMe:
                sName = text("TXT_KEY_UNKNOWN")
            sString = u"%d. %s %s" % (iRank, sName, sValue)
            if bMe:
                if len(tEntry) > 5 and tEntry[5]:
                    sString = self.colored(sString, STATE_RGB[STATE_FOREIGN])
                else:
                    sString = self.colored(sString, OWN_RGB)
            return sString

        # parts separated by tabs: label | the 1st | the 2nd or you - drawn in aligned columns (user 2026-12-11)
        lParts = [u""]
        if sLabel:
            if len(re.sub(u"<[^>]*>", u"", sLabel)) > 1:
                lParts = [sLabel + u":"]
            else:
                lParts = [sLabel]  # an icon as label: no colon
        lParts.append(entryText(lRanked[0][0], lRanked[0][1]))
        if iMyIndex == 0:
            if len(lRanked) > 1:
                lParts.append(entryText(lRanked[1][0], lRanked[1][1]))
        elif iMyIndex > 0:
            lParts.append(entryText(lRanked[iMyIndex][0], lRanked[iMyIndex][1]))
        return u"\t".join(lParts)

    def getCivRankingString(self, sLabel, valueFunction, lCivs=None, textFunction=None, sIcon=u""):
        # sIcon (user 2026-12-11): the game icon of the measure after every value; the label is then left out
        iMyTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        if lCivs is None:
            lCivs = civilizations().majors().ids()
        lEntries = []
        for iCiv in lCivs:
            pCiv = gc.getPlayer(iCiv)
            if not pCiv.isAlive():
                continue
            value = valueFunction(iCiv)
            bMe = iCiv == self.iActivePlayer
            bKnown = bMe or gc.getTeam(pCiv.getTeam()).isHasMet(iMyTeam)
            if textFunction is None:
                sValue = u"%d" % value
            else:
                sValue = textFunction(value)
            lEntries.append((pCiv.getCivilizationShortDescription(0), value, sValue, bMe, bKnown))
        if sIcon:
            sLabel = sIcon  # the icon is the label (user 2026-12-11, as RFC: one icon per line)
        return self.getRankingString(sLabel, lEntries)

    # HHG (user 2026-12-11): named rivals - the best of the group (you included) and then you, or the best rival behind
    # you when you lead the group; the ranks are the world ranks among all living civs (equal values share a rank);
    # parts separated by tabs for the aligned ranking columns
    def getGroupRankingString(self, sLabel, valueFunction, lGroup):
        iMyTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        lValues = []
        for iCiv in civilizations().majors().ids():
            if gc.getPlayer(iCiv).isAlive():
                lValues.append(valueFunction(iCiv))

        def worldRank(iValue):
            iRank = 1
            for iOther in lValues:
                if iOther > iValue:
                    iRank += 1
            return iRank

        lEntries = []
        for iCiv in lGroup:
            pCiv = gc.getPlayer(iCiv)
            if pCiv.isAlive():
                lEntries.append((-valueFunction(iCiv), iCiv != self.iActivePlayer, iCiv))
        if not lEntries:
            return u""
        lEntries.sort()

        def entryText(tEntry):
            iValue = -tEntry[0]
            iCiv = tEntry[2]
            pCiv = gc.getPlayer(iCiv)
            sName = pCiv.getCivilizationShortDescription(0)
            if iCiv != self.iActivePlayer and not gc.getTeam(pCiv.getTeam()).isHasMet(iMyTeam):
                sName = text("TXT_KEY_UNKNOWN")
            sEntry = u"%d. %s %d" % (worldRank(iValue), sName, iValue)
            if iCiv == self.iActivePlayer:
                sEntry = self.colored(sEntry, OWN_RGB)
            return sEntry

        lParts = [sLabel + u":", entryText(lEntries[0])]
        if lEntries[0][2] == self.iActivePlayer:
            if len(lEntries) > 1:
                lParts.append(entryText(lEntries[1]))
        else:
            for tEntry in lEntries:
                if tEntry[2] == self.iActivePlayer:
                    lParts.append(entryText(tEntry))
        return u"\t".join(lParts)

    # HHG: game icons of the measures (user 2026-12-11: icons in values and bars where the game has one)
    def measureIcon(self, sKind):
        if sKind == "gold":
            return u"%c" % gc.getCommerceInfo(CommerceTypes.COMMERCE_GOLD).getChar()
        if sKind == "culture":
            return u"%c" % gc.getCommerceInfo(CommerceTypes.COMMERCE_CULTURE).getChar()
        if sKind == "food":
            return u"%c" % gc.getYieldInfo(YieldTypes.YIELD_FOOD).getChar()
        if sKind == "trade":
            return u"%c" % gc.getYieldInfo(YieldTypes.YIELD_COMMERCE).getChar()
        if sKind == "faith":
            return u"%c" % CyGame().getSymbolID(FontSymbols.RELIGION_CHAR)
        if sKind == "greatpeople":
            return u"%c" % CyGame().getSymbolID(FontSymbols.GREAT_PEOPLE_CHAR)
        return u""

    def getCityRankingString(self, sLabel, tPlot, valueFunction, sIcon=u""):
        # the goal city in yellow, in red when you no longer own it
        iMyTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        lEntries = []
        for i in range(gc.getMAX_PLAYERS()):
            if not gc.getPlayer(i).isAlive():
                continue
            for city in cities.owner(i).entities():
                value = valueFunction(city)
                bMe = (city.getX(), city.getY()) == tuple(tPlot)
                bKnown = bMe or city.isRevealed(iMyTeam, False)
                lEntries.append((city.getName(), value, u"%d" % value, bMe, bKnown, bMe and i != self.iActivePlayer))
        if sIcon:
            sLabel = sIcon  # the icon is the label (user 2026-12-11, as RFC: one icon per line)
        return self.getRankingString(sLabel, lEntries)

    # class 13 (user 2026-12-11, RFC displayOwnedCivs): civs to destroy or vassalize as icons - a living civ as its
    # leaderhead (the game's leader hover), a destroyed or unborn civ as its flag; destroyed or vassal normal, you
    # hold cities in its core provinces but fewer than it does pulsing, else greyed
    def addCivTargets(self, iGoal, lEnemies):
        iMyTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        for iEnemy in lEnemies:
            pEnemy = gc.getPlayer(iEnemy)
            iCivType = pEnemy.getCivilizationType()
            szFlag = gc.getCivilizationInfo(iCivType).getButton()
            if turn() <= year(civilization(iEnemy).date.birth):
                self.addButton(iGoal, szFlag, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCivType, -1, "missing")
                continue
            if not pEnemy.isAlive():
                self.addButton(iGoal, szFlag, WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCivType, -1, "done")
                continue
            szLeader = gc.getLeaderHeadInfo(pEnemy.getLeaderType()).getButton()
            # HHG (user 2026-12-22): vassal = done (normal), at war = pulsing, at peace = greyed (was: progress by the cities
            # held in its core provinces, which the screen does not show)
            if gc.getTeam(pEnemy.getTeam()).isVassal(iMyTeam):
                sState = "done"
            elif gc.getTeam(iMyTeam).isAtWar(pEnemy.getTeam()):
                sState = "working"
            else:
                sState = "missing"
            self.addButton(iGoal, szLeader, WidgetTypes.WIDGET_LEADERHEAD, iEnemy, -1, sState)

    # class 13c (PRU2): one icon per civ - 0 cities greyed, 1 pulsing, all required normal; a destroyed civ as its
    # flag, greyed (no longer required)
    def addCivCityCounts(self, iGoal, lCivs, lCounts, iRequired):
        for i in range(len(lCivs)):
            pCiv = gc.getPlayer(lCivs[i])
            if not pCiv.isAlive():
                iCivType = pCiv.getCivilizationType()
                self.addButton(
                    iGoal, gc.getCivilizationInfo(iCivType).getButton(), WidgetTypes.WIDGET_PEDIA_JUMP_TO_CIV, iCivType,
                    -1, (lCounts[i] >= iRequired and "done") or "missing",
                )
                continue
            if lCounts[i] >= iRequired:
                sState = "done"
            elif lCounts[i] > 0:
                sState = "working"
            else:
                sState = "missing"
            self.addButton(
                iGoal, gc.getLeaderHeadInfo(pCiv.getLeaderType()).getButton(), WidgetTypes.WIDGET_LEADERHEAD, lCivs[i], -1,
                sState,
            )

    # HHG - end

    def getMultiProvinceString(self, lVictories):
        iGameTurn = turn()
        sString = ""
        for iGoal in range(len(lVictories)):
            if iGoal > 0:
                sString += "\n\n"
            sString += text("TXT_KEY_UHV_PART") + " " + str(iGoal + 1) + "\n"
            if iGameTurn > lVictories[iGoal][1]:
                sString += text("TXT_KEY_VICTORY_SCREEN_ACCOMPLISHED")
            else:
                sString += self.getProvinceString(lVictories[iGoal][0], 0)
        return sString

    def getWonderString(self, tWondersToCheck):
        sStringBuild = text("TXT_KEY_UHV_BUILD") + ":"
        sStringMiss = text("TXT_KEY_UHV_NOT_YET") + ":"
        for iWonder in tWondersToCheck:
            sWonderName = gc.getBuildingInfo(iWonder).getDescription()
            if gc.getPlayer(self.iActivePlayer).countNumBuildings(iWonder) > 0:
                sStringBuild += "  " + u"<color=0,255,0>%s</color>" % (sWonderName)
            else:
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sWonderName)
        sString = sStringBuild + "\n" + sStringMiss
        return sString

    def getProjectsString(self, tProjectsToCheck):
        sStringBuild = text("TXT_KEY_UHV_BUILD") + ":"
        sStringMiss = text("TXT_KEY_UHV_NOT_YET") + ":"
        for iProject in tProjectsToCheck:
            sProjectName = gc.getProjectInfo(iProject).getDescription()
            if gc.getTeam(self.iActivePlayer).getProjectCount(iProject) > 0:
                sStringBuild += "  " + u"<color=0,255,0>%s</color>" % (sProjectName)
            else:
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sProjectName)
        sString = sStringBuild + "\n" + sStringMiss
        return sString

    def getCounterString(
        self, iCounter, iRequired, bInverse=False, bRound=False, bPercentage=False
    ):
        if bRound:
            iNewCounter = "%.2f" % iCounter
        else:
            iNewCounter = iCounter
        if bPercentage:
            sNewCounter = str(iNewCounter) + "%"
        else:
            sNewCounter = str(iNewCounter)
        if not bInverse:
            sString = (
                text("TXT_KEY_UHV_CURRENTLY")
                + ": "
                + self.determineColor(iCounter >= iRequired, sNewCounter)
            )
        else:
            sString = (
                text("TXT_KEY_UHV_CURRENTLY")
                + ": "
                + self.determineColor(iCounter <= iRequired, sNewCounter)
            )
        return sString

    def getNumColoniesString(self, iRequired, bTradingCompanies=False):
        iCount = Victory.getNumRealColonies(self.iActivePlayer)
        sString = (
            text("TXT_KEY_UHV_COLONIES") + ": " + self.determineColor(iCount >= iRequired, iCount)
        )
        if bTradingCompanies:
            sString += "\n" + self.getProjectsString(
                (Project.WEST_INDIA_COMPANY, Project.EAST_INDIA_COMPANY)
            )
        return sString

    def determineColor(self, bVal, sTextGood, sTextBad=""):
        if sTextBad == "":
            sTextBad = sTextGood
        if bVal:
            sString = u"<color=0,255,0>%s</color>" % (sTextGood)
        else:
            sString = u"<color=255,54,6>%s</color>" % (sTextBad)
        return sString

    def checkCity(self, tPlot, iCiv, cityName, bCityUHV=False, bCustomColor=False):
        x, y = tPlot
        # HHG: only what the player knows - unexplored tile or owner not met: "<city> ruled by unknown"
        sOwner = self.getKnownCityOwner(tPlot)
        if sOwner is None:
            return text("TXT_KEY_UHV_CITY_RULER", cityName, text("TXT_KEY_UNKNOWN"))
        if not gc.getMap().plot(x, y).isCity():
            return u"<color=255,54,6>%s</color>" % (
                cityName + " " + text("TXT_KEY_UHV_CITY_NOT_EXIST")
            )
        iOwner = gc.getMap().plot(x, y).getPlotCity().getOwner()
        if not bCityUHV:
            if iOwner != iCiv:
                return u"<color=255,54,6>%s</color>" % (
                    text("TXT_KEY_UHV_CITY_NOT_OWNED") + " " + cityName
                )
        elif not bCustomColor:
            return (
                text(  # HHG: one sentence key (was TXT_KEY_UHV_CONTROLLER_OF + city + ": " + civ)
                    "TXT_KEY_UHV_CITY_RULER",
                    cityName,
                    self.determineColor(iOwner == iCiv, sOwner),
                )
            )
        return -1

    # HHG - start: the owner of a goal city as the player knows it: None while the tile is unexplored or the owner
    # not met; u"" for an explored tile without a city
    def getKnownCityOwner(self, tPlot):
        pPlot = gc.getMap().plot(tPlot[0], tPlot[1])
        iTeam = gc.getPlayer(self.iActivePlayer).getTeam()
        if not pPlot.isRevealed(iTeam, False):
            return None
        if not pPlot.isCity():
            return u""
        iOwner = pPlot.getPlotCity().getOwner()
        pOwner = gc.getPlayer(iOwner)
        if iOwner != self.iActivePlayer and not pOwner.isBarbarian() and not gc.getTeam(iTeam).isHasMet(pOwner.getTeam()):
            return None
        return pOwner.getCivilizationShortDescription(0)

    # HHG - end

    def checkScores(self, tCompetitors):
        iOwnRank = gc.getGame().getTeamRank(self.iActivePlayer)
        sStringLower = text("TXT_KEY_UHV_LOWER_SCORE") + ":"
        sStringHigher = text("TXT_KEY_UHV_HIGHER_SCORE") + ":"
        sStringUnkown = text("TXT_KEY_UHV_UNKNOWN_SCORE") + ":"
        iGameTurn = turn()
        for iLoopPlayer in tCompetitors:
            pTestPlayer = gc.getPlayer(iLoopPlayer)
            sCivShortName = pTestPlayer.getCivilizationShortDescription(0)  # HHG: was str() of the key (fails on umlauts)
            # unknown: if not yet born, or alive but no contact
            if iGameTurn <= year(civilization(iLoopPlayer).date.birth) or (
                not gc.getPlayer(self.iActivePlayer).canContact(iLoopPlayer)
                and pTestPlayer.isAlive()
            ):
                sStringUnkown += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            elif gc.getGame().getTeamRank(iLoopPlayer) < iOwnRank:
                sStringHigher += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            else:
                sStringLower += "  " + u"<color=0,255,0>%s</color>" % (sCivShortName)
        sString = sStringLower + "\n" + sStringHigher + "\n" + sStringUnkown
        return sString

    def CollapseOrVassal(self, lEnemies):
        sStringConq = text("TXT_KEY_UHV_COLLAPSE_OR_VASSALIZE") + ":"
        sStringMiss = text("TXT_KEY_UHV_NOT_YET") + ":"
        iGameTurn = turn()
        for iEnemy in lEnemies:
            teamOwn = gc.getTeam(self.iActivePlayer)
            pEnemy = gc.getPlayer(iEnemy)
            teamEnemy = gc.getTeam(iEnemy)
            sCivShortName = pEnemy.getCivilizationShortDescription(0)  # HHG: was str() of the key (fails on umlauts)
            if (pEnemy.isAlive() and not teamEnemy.isVassal(teamOwn.getID())) or iGameTurn <= year(
                civilization(iEnemy).date.birth
            ):
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            else:
                sStringConq += "  " + u"<color=0,255,0>%s</color>" % (sCivShortName)
        sString = sStringConq + "\n" + sStringMiss
        return sString

    def ConquerOrVassal(self, lEnemies):
        sStringConq = text("TXT_KEY_UHV_CONQUER_OR_VASSALIZE") + ":"
        sStringMiss = text("TXT_KEY_UHV_NOT_YET") + ":"
        iGameTurn = turn()
        for lEnemy in lEnemies:
            iEnemyCiv = lEnemy[0]
            iEnemyProvince = lEnemy[1]
            pActivePlayer = gc.getPlayer(self.iActivePlayer)
            teamOwn = gc.getTeam(self.iActivePlayer)
            pEnemy = gc.getPlayer(iEnemyCiv)
            teamEnemy = gc.getTeam(iEnemyCiv)
            sCivShortName = pEnemy.getCivilizationShortDescription(0)  # HHG: was str() of the key (fails on umlauts)
            if iGameTurn <= year(civilization(iEnemyCiv).date.birth):
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            elif (
                not pEnemy.isAlive()
                and pActivePlayer.getProvinceCurrentState(iEnemyProvince) < ProvinceStatus.CONQUER
            ):
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            elif (
                pEnemy.isAlive()
                and not teamEnemy.isVassal(teamOwn.getID())
                and pActivePlayer.getProvinceCurrentState(iEnemyProvince) < ProvinceStatus.CONQUER
            ):
                sStringMiss += "  " + u"<color=255,54,6>%s</color>" % (sCivShortName)
            else:
                sStringConq += "  " + u"<color=0,255,0>%s</color>" % (sCivShortName)
        sString = sStringConq + "\n" + sStringMiss
        return sString

    def RichestString(self):
        pPlayer = gc.getPlayer(self.iActivePlayer)
        iPlayerGold = pPlayer.getGold()
        iGold = 0
        iRichestPlayer = -1
        for iCiv in civilizations().majors().ids():
            if iCiv == self.iActivePlayer:
                continue
            if gc.getPlayer(iCiv).isAlive():
                if gc.getPlayer(iCiv).getGold() > iGold:
                    iGold = gc.getPlayer(iCiv).getGold()
                    iRichestPlayer = iCiv
        sText = text("TXT_KEY_UHV_GOLD")
        sUnit = "%s" % (
            u"<font=5>%c</font>" % (gc.getCommerceInfo(CommerceTypes.COMMERCE_GOLD).getChar())
        )
        sString = self.getCompetition(iPlayerGold, iGold, iRichestPlayer, sText, sUnit)
        return sString

    def getCompetition(self, iNum, iNumEnemy, iEnemy, sText, sUnit, iNumMin=0):
        sString = ""
        if sUnit != "":
            sString += (
                sText + ": " + self.determineColor(iNum > iNumEnemy, str(iNum)) + " " + sUnit
            )
        else:
            sString += sText + ": " + self.determineColor(iNum > iNumEnemy, str(iNum))
        if iNumMin > 0:
            sBest = text("TXT_KEY_UHV_SATISFY")
        else:
            sBest = text("TXT_KEY_UHV_BEST")
        sString += (
            "   "
            + sBest
            + ": "
            + self.determineColor(
                iNum > iNumEnemy and iNum >= iNumMin,
                text("TXT_KEY_POPUP_YES"),
                text("TXT_KEY_POPUP_NO"),
            )
        )
        if sUnit != "":
            sString += (
                "\n"
                + text("TXT_KEY_UHV_BEST_COMPETITOR")
                + ": "
                + self.determineColor(iNum > iNumEnemy, str(iNumEnemy))
                + " "
                + sUnit
            )
        else:
            sString += (
                "\n"
                + text("TXT_KEY_UHV_BEST_COMPETITOR")
                + ": "
                + self.determineColor(iNum > iNumEnemy, str(iNumEnemy))
            )
        if iEnemy != -1:
            pEnemyPlayer = gc.getPlayer(iEnemy)
            sString += ", " + pEnemyPlayer.getCivilizationShortDescription(0)
        return sString

    def getLandCompetition(self, fLand, fLandEnemy, iEnemy, sText):
        bVal = fLand > fLandEnemy
        sLand = "%.2f" % fLand + "%"
        sOtherLand = "%.2f" % fLandEnemy + "%"
        sString = ""
        sString += sText + ": " + self.determineColor(bVal, sLand)
        sString += (
            "   "
            + text("TXT_KEY_UHV_BEST")
            + ": "
            + self.determineColor(bVal, text("TXT_KEY_POPUP_YES"), text("TXT_KEY_POPUP_NO"))
        )
        sString += (
            "\n"
            + text("TXT_KEY_UHV_BEST_COMPETITOR")
            + ": "
            + self.determineColor(bVal, sOtherLand)
        )
        if iEnemy != -1:
            pEnemyPlayer = gc.getPlayer(iEnemy)
            sString += ", " + pEnemyPlayer.getCivilizationShortDescription(0)
        return sString

    def getEmptyTexts(self):
        return (u"", u"", u"")
