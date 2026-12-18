# HHG 2026-12-14: speed measurement (PERF_LOG): every @handler call is timed; one line per game turn and summaries
# in PythonDbg.log; the building cost callback (CvGameUtils.getBuildingCostMod) is counted via perfCallback
from BugEventManager import g_eventManager as events
from CvPythonExtensions import CyGlobalContext
import inspect
import time

# HHG - start: speed measurement
PERF_LOG = False  # HHG: on for the speed measurement round; set to False afterwards
PERF_SUMMARY_TURNS = 50  # summary of the largest totals every N game turns

_perf = {
    "depth": 0,  # nesting of handlers (events fired inside handlers): Python time counts top-level calls only
    "python": 0.0,  # top-level handler seconds since the last game turn start
    "turn": {},  # handler name -> [calls, seconds] since the last game turn start
    "total": {},  # handler name -> [calls, seconds] since the game was started or loaded
    "callback": [0, 0.0],  # building cost callback since the last game turn start: calls, seconds
    "callback_total": [0, 0.0],
    "turn_start": None,  # time.clock() at the last game turn start
    "turn_no": -1,
    "turns": 0,  # measured turns
    "turn_seconds": 0.0,
    "python_seconds": 0.0,
    "human_alive": None,
}


def _perfAdd(name, seconds):
    for table in (_perf["turn"], _perf["total"]):
        entry = table.get(name)
        if entry is None:
            table[name] = [1, seconds]
        else:
            entry[0] += 1
            entry[1] += seconds


def perfCallback(seconds):
    # building cost callback (called by the DLL for every building cost query)
    _perf["callback"][0] += 1
    _perf["callback"][1] += seconds
    _perf["callback_total"][0] += 1
    _perf["callback_total"][1] += seconds
    if _perf["depth"] == 0:
        _perf["python"] += seconds


def _perfTop(table, n):
    items = [(entry[1], name, entry[0]) for name, entry in table.items()]
    items.sort()
    items.reverse()
    return items[:n]


def _perfSummary(reason):
    iTurns = max(1, _perf["turns"])
    print(
        "PERF summary (%s): %d turns, %.1f s total, %.2f s per turn, Python %.2f s per turn, cost callback %d calls %.1f s"
        % (
            reason,
            _perf["turns"],
            _perf["turn_seconds"],
            _perf["turn_seconds"] / iTurns,
            _perf["python_seconds"] / iTurns,
            _perf["callback_total"][0],
            _perf["callback_total"][1],
        )
    )
    for seconds, name, calls in _perfTop(_perf["total"], 15):
        print("PERF   %-45s %8.1f s %8d calls %8.1f ms per turn" % (name, seconds, calls, seconds * 1000.0 / iTurns))


def _perfBeginGameTurn(args):
    # registered first, so it runs before the other BeginGameTurn handlers: closes the previous turn
    iGameTurn = args[0]
    now = time.clock()
    if _perf["turn_start"] is not None:
        fTurn = now - _perf["turn_start"]
        _perf["turns"] += 1
        _perf["turn_seconds"] += fTurn
        _perf["python_seconds"] += _perf["python"]
        top = ", ".join(["%s %.0f" % (name, seconds * 1000.0) for seconds, name, calls in _perfTop(_perf["turn"], 5)])
        print(
            "PERF turn %d: %.2f s, Python %.2f s, cost callback %d calls %.0f ms | top ms: %s"
            % (
                _perf["turn_no"],
                fTurn,
                _perf["python"],
                _perf["callback"][0],
                _perf["callback"][1] * 1000.0,
                top,
            )
        )
        if _perf["turns"] % PERF_SUMMARY_TURNS == 0:
            _perfSummary("every %d turns" % PERF_SUMMARY_TURNS)
    # first turn start with a living human after the autoplay
    pGame = CyGlobalContext().getGame()
    bAlive = CyGlobalContext().getPlayer(pGame.getActivePlayer()).isAlive()
    if bAlive and _perf["human_alive"] is False and _perf["turns"] > 0:
        _perfSummary("end of autoplay")
    _perf["human_alive"] = bAlive
    _perf["turn"] = {}
    _perf["callback"] = [0, 0.0]
    _perf["python"] = 0.0
    _perf["turn_no"] = iGameTurn
    _perf["turn_start"] = now


if PERF_LOG:
    events.addEventHandler("BeginGameTurn", _perfBeginGameTurn)
# HHG - end


def handler(event):
    def handler_decorator(func):
        arg_names = inspect.getargspec(func)[0]
        perf_name = "%s.%s" % (func.__module__, func.__name__)  # HHG: speed measurement

        def handler_func(args):
            if not PERF_LOG:
                return func(*args[: len(arg_names)])
            # HHG - start: speed measurement
            _perf["depth"] += 1
            t0 = time.clock()
            try:
                return func(*args[: len(arg_names)])
            finally:
                seconds = time.clock() - t0
                _perf["depth"] -= 1
                _perfAdd(perf_name, seconds)
                if _perf["depth"] == 0:
                    _perf["python"] += seconds
            # HHG - end

        handler_func.__name__ = func.__name__
        handler_func.__module__ = func.__module__
        handler_func.func_name = func.func_name

        events.addEventHandler(event, handler_func)
        return handler_func

    return handler_decorator


def popup_handler(event_id):
    def handler_decorator(func):
        events.addCustomEvent(event_id, func.__name__, func, noop)
        return func

    return handler_decorator


def noop(*args, **kwargs):
    pass


events.addEvent("firstCity")


@handler("cityAcquiredAndKept")
def firstCityOnCityAcquiredAndKept(iPlayer, city):
    if city.isCapital():
        events.fireEvent("firstCity", city)


@handler("cityBuilt")
def firstCityOnCityBuilt(city):
    if city.isCapital():
        events.fireEvent("firstCity", city)
