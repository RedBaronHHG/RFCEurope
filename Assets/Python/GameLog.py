# HHG (2026-12-18): game progress lines in PythonDbg.log, as in RFCCW (see Core.info/debug/warn/error):
# one INFO line per game turn (turn, year, seconds the turn took), the start and end of the autoplay, players alive/dead
from CvPythonExtensions import CyGlobalContext
from Core import civ_name, info
from Events import handler
import time

gc = CyGlobalContext()

# time.clock() is precise; time.time() is rounded to 128 s by the game's single-precision FPU setting
_state = {"turn_start": None, "turn": -1, "autoplay": False, "autoplay_start": None, "autoplay_turns": 0}


def _human_alive():
    return gc.getPlayer(gc.getGame().getActivePlayer()).isAlive()


def _year(iTurn):
    return gc.getGame().getTurnYear(iTurn)


@handler("GameStart")
def logGameStart():
    _startSession("game start")


@handler("OnLoad")
def logGameLoad():
    _startSession("game load")


def _startSession(sWhat):
    pGame = gc.getGame()
    iTurn = pGame.getGameTurn()
    iHuman = pGame.getActivePlayer()
    info("game", "%s: turn %d (%d), human %s", (sWhat, iTurn, _year(iTurn), civ_name(iHuman)))
    _state["turn_start"] = None
    _state["autoplay"] = not _human_alive()
    _state["autoplay_turns"] = 0
    if _state["autoplay"]:
        _state["autoplay_start"] = time.clock()
        info("game", "autoplay start: turn %d (%d)", (iTurn, _year(iTurn)))


@handler("BeginGameTurn")
def logBeginGameTurn(iGameTurn):
    now = time.clock()
    if _state["turn_start"] is not None:
        iTurn = _state["turn"]
        info("game", "turn %d (%d): %.1f s", (iTurn, _year(iTurn), now - _state["turn_start"]))
    if _state["autoplay"]:
        if _human_alive():
            _state["autoplay"] = False
            fSeconds = now - (_state["autoplay_start"] or now)
            info(
                "game",
                "autoplay end: turn %d (%d), %d turns in %.0f s",
                (iGameTurn, _year(iGameTurn), _state["autoplay_turns"], fSeconds),
            )
        else:
            _state["autoplay_turns"] += 1
    _state["turn"] = iGameTurn
    _state["turn_start"] = now


@handler("setPlayerAlive")
def logSetPlayerAlive(iPlayer, bNewValue):
    if bNewValue:
        info("game", "alive: %s", civ_name(iPlayer))
    else:
        info("game", "dead: %s", civ_name(iPlayer))
