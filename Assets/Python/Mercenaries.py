from CvPythonExtensions import *
from Core import (
    civilization,
    civilizations,
    message,
    human,
    text,
    turn,
    cities,
    units,
    region,
)
from CoreTypes import Civ, SpecialParameter, Religion, Promotion, Unit, Province
from Events import handler
from PyUtils import percentage_chance, rand, choice
from StoredData import data
from Consts import MessageData

gc = CyGlobalContext()
ArtFileMgr = CyArtFileMgr()


class MercArea(object):
    # HHG: the hiring area of a mercenary = named regions (Provinces/CIV4RegionInfos.xml) and single provinces, in this
    # order (duplicates kept, as the former joined lists); read on first use - the XML loads after the Python modules
    def __init__(self, lParts):
        self.lParts = lParts
        self.lProvinces = None

    def provinces(self):
        if self.lProvinces is None:
            lProvinces = []
            for part in self.lParts:
                if isinstance(part, str):
                    lProvinces.extend(list(region(part)))
                else:
                    lProvinces.append(part)
            self.lProvinces = lProvinces
        return self.lProvinces

    def __iter__(self):
        return iter(self.provinces())

    def __contains__(self, iProvince):
        return iProvince in self.provinces()

    def __len__(self):
        return len(self.provinces())

    def __getitem__(self, iIndex):
        return self.provinces()[iIndex]


def area(*lParts):
    # HHG: area("REGION_BALKANS", Province.CONSTANTINOPLE) -> MercArea
    return MercArea(lParts)


# list of all available mercs, unit type, text key name, start turn, end turn, provinces (HHG: area(...)), blocked by religions, odds
# note that the province list is treated as a set (only iProvince in list or Set(list) are ever called)
# the odds show the odds of the merc to appear every turn, this is nothing more than a delay on when the merc would appear (90-100 means right at the date, 10-30 should be good for most mercs)
lMercList = [
    [Unit.AXEMAN, "TXT_KEY_MERC_SERBIAN", 60, 108, area("REGION_BALKANS"), [], 20],
    [Unit.ARCHER, "TXT_KEY_MERC_SERBIAN", 60, 108, area("REGION_BALKANS"), [], 20],
    [
        Unit.HORSE_ARCHER,
        "TXT_KEY_MERC_KHAZAR",
        25,
        90,
        area("REGION_BALKANS", Province.CONSTANTINOPLE),
        [],
        20,
    ],
    [
        Unit.HORSE_ARCHER,
        "TXT_KEY_MERC_KHAZAR",
        25,
        108,
        area("REGION_BALKANS", Province.CONSTANTINOPLE),
        [],
        20,
    ],
    [
        Unit.HORSE_ARCHER,
        "TXT_KEY_MERC_AVAR",
        25,
        75,
        area("REGION_BALKANS", "REGION_AUSTRIA_BOHEMIA", "REGION_HUNGARY", Province.CONSTANTINOPLE),
        [],
        20,
    ],
    [
        Unit.HORSE_ARCHER,
        "TXT_KEY_MERC_AVAR",
        25,
        75,
        area("REGION_BALKANS", "REGION_AUSTRIA_BOHEMIA", "REGION_HUNGARY", Province.CONSTANTINOPLE),
        [],
        20,
    ],
    [Unit.MOUNTED_INFANTRY, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.MOUNTED_INFANTRY, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_GERMANY"), [], 20],
    [Unit.MOUNTED_INFANTRY, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_IBERIA"), [], 20],
    [Unit.ARCHER, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.ARCHER, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_GERMANY"), [], 20],
    [Unit.ARCHER, "TXT_KEY_MERC_GENERIC", 50, 80, area("REGION_IBERIA"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_GERMANY"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_IBERIA"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_POLAND"), [], 20],
    [Unit.CROSSBOWMAN, "TXT_KEY_MERC_GENERIC", 100, 200, area("REGION_HUNGARY"), [], 20],
    [
        Unit.CROSSBOWMAN,
        "TXT_KEY_MERC_GENERIC",
        100,
        200,
        area("REGION_LEVANT"),
        [],
        20,
    ],
    [Unit.LONGBOWMAN, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.LONGBOWMAN, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_GERMANY"), [], 20],
    [Unit.LONGBOWMAN, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_IBERIA"), [], 20],
    [Unit.LONGBOWMAN, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.LONGBOWMAN, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_BALKANS"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_GERMANY"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_IBERIA"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_POLAND"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_HUNGARY"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_BALKANS"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_RUTHENIA"), [], 20],
    [Unit.SPEARMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_LEVANT"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_GERMANY"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_IBERIA"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_POLAND"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_HUNGARY"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_BALKANS"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_RUTHENIA"), [], 20],
    [Unit.SWORDSMAN, "TXT_KEY_MERC_GENERIC", 50, 150, area("REGION_LEVANT"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_GERMANY"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_IBERIA"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_POLAND"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_HUNGARY"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_BALKANS"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_RUTHENIA"), [], 20],
    [Unit.KNIGHT, "TXT_KEY_MERC_GENERIC", 200, 300, area("REGION_LEVANT"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_NORTHERN_FRANCE"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_GERMANY"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_IBERIA"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_BRITISH_ISLES"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_POLAND"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_HUNGARY"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_BALKANS"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_RUTHENIA"), [], 20],
    [Unit.MUSKETMAN, "TXT_KEY_MERC_GENERIC", 300, 400, area("REGION_LEVANT"), [], 20],
    [
        Unit.TEMPLAR,
        "TXT_KEY_MERC_TEMPLAR",
        170,
        300,
        area("REGION_LEVANT"),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [
        Unit.TEMPLAR,
        "TXT_KEY_MERC_TEMPLAR",
        170,
        300,
        area("REGION_LEVANT"),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [
        Unit.TEMPLAR,
        "TXT_KEY_MERC_TEMPLAR",
        170,
        300,
        area(Province.JERUSALEM),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [
        Unit.TEUTONIC,
        "TXT_KEY_MERC_TEUTONIC",
        170,
        300,
        area("REGION_LEVANT"),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [
        Unit.TEUTONIC,
        "TXT_KEY_MERC_TEUTONIC",
        170,
        300,
        area("REGION_LEVANT"),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [
        Unit.TEUTONIC,
        "TXT_KEY_MERC_TEUTONIC",
        170,
        300,
        area(Province.JERUSALEM),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        50,
    ],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 217, 233, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 233, 249, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 249, 265, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 265, 281, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 281, 296, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 296, 311, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 311, 327, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 327, 343, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 343, 359, area("REGION_ITALY"), [], 10],
    [Unit.CONDOTTIERI, "TXT_KEY_MERC_ITALIAN", 359, 375, area("REGION_ITALY"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 233, 243, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 243, 253, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 253, 263, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 263, 273, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 273, 283, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 283, 293, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 293, 303, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 303, 313, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 238, 248, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 248, 258, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 258, 268, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 268, 278, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 278, 288, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 288, 298, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_PIKEMAN, "TXT_KEY_MERC_SWISS", 298, 308, area("REGION_SWISS_RECRUITING"), [], 10],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        129,
        144,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        10,
    ],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        144,
        159,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        10,
    ],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        159,
        174,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        10,
    ],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        174,
        189,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        10,
    ],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        189,
        214,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        20,
    ],
    [
        Unit.VARANGIAN_GUARD,
        "TXT_KEY_MERC_VARANGIAN",
        214,
        239,
        area(Province.CONSTANTINOPLE),
        [Religion.ISLAM],
        20,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        120,
        140,
        area(Province.DENMARK, Province.SKANELAND),
        [],
        10,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        140,
        160,
        area(Province.DENMARK, Province.SKANELAND),
        [],
        10,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        160,
        170,
        area("REGION_SCANDINAVIA"),
        [],
        10,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        170,
        180,
        area("REGION_SCANDINAVIA"),
        [],
        10,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        180,
        190,
        area("REGION_SCANDINAVIA"),
        [],
        10,
    ],
    [
        Unit.DENMARK_HUSKARL,
        "TXT_KEY_MERC_DANISH",
        190,
        200,
        area("REGION_SCANDINAVIA"),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        188,
        198,
        area(Province.CATALONIA, Province.ARAGON),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        198,
        208,
        area(Province.CATALONIA, Province.ARAGON),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        208,
        218,
        area(Province.CATALONIA, Province.ARAGON),
        [],
        15,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        218,
        228,
        area(Province.CATALONIA, Province.ARAGON, Province.VALENCIA),
        [],
        15,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        228,
        238,
        area(Province.CATALONIA, Province.ARAGON, Province.VALENCIA),
        [],
        15,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        238,
        248,
        area(Province.CATALONIA, Province.ARAGON, Province.VALENCIA),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        248,
        258,
        area(Province.CATALONIA, Province.ARAGON, Province.VALENCIA),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        258,
        267,
        area(Province.CATALONIA, Province.ARAGON, Province.VALENCIA),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        234,
        246,
        area(Province.THESSALY, Province.THESSALONIKI),
        [],
        10,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        246,
        258,
        area(Province.THESSALY, Province.THESSALONIKI),
        [],
        15,
    ],
    [
        Unit.ARAGON_ALMOGAVAR,
        "TXT_KEY_MERC_ARAGON",
        258,
        270,
        area(Province.THESSALY, Province.THESSALONIKI),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        375,
        385,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        385,
        395,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        395,
        405,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        405,
        415,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        415,
        425,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.MOROCCO_BLACKGUARD,
        "TXT_KEY_MERC_MOROCCO",
        425,
        430,
        area(Province.MOROCCO, Province.ORAN, Province.TETOUAN, Province.MARRAKESH, Province.FEZ),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        359,
        375,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        375,
        390,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        390,
        405,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        405,
        420,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        420,
        435,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        435,
        450,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        450,
        460,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        460,
        470,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        470,
        480,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        480,
        490,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.HACKAPELL,
        "TXT_KEY_MERC_FINNISH",
        490,
        500,
        area(Province.OSTERLAND, Province.NORRLAND, Province.KARELIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        350,
        360,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        360,
        370,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        370,
        380,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        380,
        390,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        390,
        400,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        357,
        366,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        366,
        375,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.REITER,
        "TXT_KEY_MERC_GERMAN",
        375,
        384,
        area(Province.SILESIA, Province.LESSER_POLAND, Province.MASOVIA, Province.GREATER_POLAND, Province.POMERANIA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        300,
        320,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        5,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        320,
        340,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        5,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        340,
        360,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        5,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        360,
        380,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        380,
        400,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        400,
        420,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        420,
        440,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        440,
        460,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        460,
        480,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.ZAPOROZHIAN_COSSACK,
        "TXT_KEY_MERC_ZAPOROZHIAN",
        480,
        500,
        area(Province.ZAPORIZHIA, Province.KIEV, Province.SLOBODA),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        350,
        370,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        370,
        390,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        390,
        410,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        410,
        425,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        425,
        440,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        440,
        455,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        455,
        470,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        470,
        485,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [
        Unit.DON_COSSACK,
        "TXT_KEY_MERC_DON",
        485,
        500,
        area(Province.KUBAN, Province.DONETS),
        [],
        10,
    ],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 300, 310, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 310, 320, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 320, 330, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 330, 340, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 340, 350, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 350, 360, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 360, 370, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 370, 380, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 380, 390, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 390, 400, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 335, 345, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 345, 355, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 355, 365, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 365, 375, area("REGION_GERMANY"), [], 10],
    [Unit.DOPPELSOLDNER, "TXT_KEY_MERC_GERMAN", 375, 385, area("REGION_GERMANY"), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 390, 400, area(Province.IRELAND), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 400, 410, area(Province.IRELAND), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 410, 420, area(Province.IRELAND), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 420, 430, area(Province.IRELAND), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 430, 440, area(Province.IRELAND), [], 10],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 440, 450, area(Province.IRELAND), [], 15],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 450, 460, area(Province.IRELAND), [], 15],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 460, 470, area(Province.IRELAND), [], 15],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 470, 480, area(Province.IRELAND), [], 15],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 480, 490, area(Province.IRELAND), [], 15],
    [Unit.IRISH_BRIGADE, "TXT_KEY_MERC_IRISH", 490, 500, area(Province.IRELAND), [], 15],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        280,
        295,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        295,
        310,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        310,
        325,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        325,
        340,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        340,
        355,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        355,
        370,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        370,
        385,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        385,
        400,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        400,
        415,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.STRADIOT,
        "TXT_KEY_MERC_BALKAN",
        415,
        430,
        area("REGION_BALKANS", Province.CALABRIA, Province.APULIA),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        340,
        355,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        355,
        370,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        370,
        395,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        395,
        410,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        410,
        425,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        425,
        440,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.WAARDGELDER,
        "TXT_KEY_MERC_BALKAN",
        440,
        450,
        area(Province.HOLLAND, Province.FLANDERS),
        [],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        160,
        170,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        170,
        180,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        180,
        190,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        190,
        200,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        200,
        210,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        210,
        217,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        175,
        190,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.NAFFATUN,
        "TXT_KEY_MERC_ARABIAN",
        190,
        205,
        area("REGION_LEVANT"),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        160,
        170,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        170,
        180,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        175,
        185,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        30,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        180,
        190,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        15,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        185,
        195,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        30,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        190,
        200,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        15,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        195,
        205,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        30,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        200,
        210,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TURKOPOLES,
        "TXT_KEY_MERC_TURKISH",
        210,
        217,
        area("REGION_LEVANT", Province.EGYPT),
        [Religion.ISLAM, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        434,
        444,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        444,
        454,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        454,
        464,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        464,
        474,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        15,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        474,
        484,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        15,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        484,
        494,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        15,
    ],
    [
        Unit.WALLOON_GUARD,
        "TXT_KEY_MERC_WALLOON",
        494,
        500,
        area(Province.FLANDERS, Province.LORRAINE, Province.PICARDY),
        [Religion.ISLAM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        20,
    ],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 375, 385, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 385, 395, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 395, 405, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 405, 415, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 415, 425, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 425, 435, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 435, 445, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 430, 440, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 445, 455, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 440, 450, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 455, 465, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 450, 460, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 465, 475, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 460, 470, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 475, 485, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 470, 480, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 485, 495, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 480, 490, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 485, 495, area("REGION_SWISS_RECRUITING"), [], 15],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 490, 500, area("REGION_SWISS_RECRUITING"), [], 10],
    [Unit.SWISS_GUN, "TXT_KEY_MERC_SWISS", 485, 500, area("REGION_SWISS_RECRUITING"), [], 20],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        240,
        255,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        5,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        255,
        270,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        5,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        270,
        285,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        285,
        300,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        300,
        315,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        315,
        330,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        330,
        345,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        345,
        360,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        360,
        375,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        10,
    ],
    [
        Unit.LIPKA_TATAR,
        "TXT_KEY_MERC_BALTIC",
        375,
        385,
        area("REGION_BALTIC", Province.POLOTSK, Province.SUDOVIA, Province.MINSK),
        [],
        5,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        380,
        390,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        390,
        400,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        400,
        410,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        410,
        420,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        420,
        430,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        430,
        440,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        440,
        450,
        area(Province.SCOTLAND),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        450,
        460,
        area(Province.SCOTLAND),
        [],
        15,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        460,
        470,
        area(Province.SCOTLAND),
        [],
        15,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        470,
        480,
        area(Province.SCOTLAND),
        [],
        15,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        480,
        490,
        area(Province.SCOTLAND),
        [],
        15,
    ],
    [
        Unit.HIGHLANDER_GUN,
        "TXT_KEY_MERC_SCOTTISH",
        490,
        500,
        area(Province.SCOTLAND),
        [],
        15,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        42,
        57,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        57,
        72,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        72,
        87,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        87,
        102,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        102,
        117,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        117,
        132,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        132,
        147,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        147,
        162,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        162,
        177,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        177,
        192,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.ZANJI,
        "TXT_KEY_MERC_AFRICAN",
        192,
        200,
        area("REGION_MAGHREB", Province.EGYPT),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        50,
        65,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        65,
        80,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        80,
        95,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        95,
        110,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        110,
        125,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        125,
        140,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        140,
        165,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        165,
        180,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        180,
        195,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        195,
        210,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        210,
        225,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        225,
        240,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        240,
        255,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.TOUAREG,
        "TXT_KEY_MERC_AFRICAN",
        255,
        266,
        area(Province.MOROCCO, Province.MARRAKESH, Province.TETOUAN, Province.ORAN, Province.FEZ),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 37, 48, area(Province.EGYPT), [], 5],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 48, 58, area(Province.EGYPT), [], 10],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 58, 68, area(Province.EGYPT), [], 10],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 68, 78, area(Province.EGYPT), [], 10],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 78, 88, area(Province.EGYPT), [], 10],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 88, 98, area(Province.EGYPT), [], 10],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 98, 108, area(Province.EGYPT), [], 10],
    [
        Unit.NUBIAN_LONGBOWMAN,
        "TXT_KEY_MERC_NUBIAN",
        108,
        118,
        area(Province.EGYPT),
        [],
        10,
    ],
    [
        Unit.NUBIAN_LONGBOWMAN,
        "TXT_KEY_MERC_NUBIAN",
        118,
        128,
        area(Province.EGYPT),
        [],
        10,
    ],
    [
        Unit.NUBIAN_LONGBOWMAN,
        "TXT_KEY_MERC_NUBIAN",
        128,
        139,
        area(Province.EGYPT),
        [],
        10,
    ],
    [Unit.NUBIAN_LONGBOWMAN, "TXT_KEY_MERC_NUBIAN", 139, 150, area(Province.EGYPT), [], 5],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        180,
        195,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        5,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        195,
        210,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        5,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        210,
        225,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        225,
        240,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        240,
        255,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        255,
        270,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        270,
        285,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        285,
        300,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        300,
        315,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        315,
        330,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        330,
        345,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        345,
        360,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        10,
    ],
    [
        Unit.HIGHLANDER,
        "TXT_KEY_MERC_SCOTTISH",
        360,
        370,
        area(Province.SCOTLAND, Province.NORTHUMBRIA, Province.THE_ISLES),
        [],
        5,
    ],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 200, 220, area(Province.WALES), [], 5],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 220, 240, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 240, 260, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 260, 280, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 280, 300, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 300, 320, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 320, 340, area(Province.WALES), [], 10],
    [Unit.WELSH_LONGBOWMAN, "TXT_KEY_MERC_WELSH", 340, 350, area(Province.WALES), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 80, 100, area("REGION_ASIA_MINOR"), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 100, 120, area("REGION_ASIA_MINOR"), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 120, 140, area("REGION_ASIA_MINOR"), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 140, 160, area("REGION_ASIA_MINOR"), [], 10],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 160, 180, area("REGION_ASIA_MINOR"), [], 10],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 80, 100, area(Province.CONSTANTINOPLE), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 100, 120, area(Province.CONSTANTINOPLE), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 120, 140, area(Province.CONSTANTINOPLE), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 140, 160, area(Province.CONSTANTINOPLE), [], 5],
    [Unit.TAGMATA, "TXT_KEY_MERC_GREEK", 160, 180, area(Province.CONSTANTINOPLE), [], 5],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        260,
        280,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        280,
        300,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        300,
        320,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        320,
        340,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        340,
        360,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        360,
        380,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        380,
        400,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        400,
        420,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        420,
        440,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        10,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        440,
        450,
        area(Province.ORAN, Province.ALGIERS, Province.IFRIQIYA, Province.CYRENAICA, Province.TRIPOLITANIA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        260,
        280,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        280,
        300,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        300,
        320,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        320,
        340,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        340,
        360,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        360,
        380,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        380,
        400,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        400,
        420,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        420,
        440,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.CORSAIR,
        "TXT_KEY_MERC_CORSAIR",
        440,
        450,
        area(Province.IFRIQIYA),
        [Religion.CATHOLICISM, Religion.ORTHODOXY, Religion.PROTESTANTISM],
        5,
    ],
    [
        Unit.MAMLUK_HEAVY_CAVALRY,
        "TXT_KEY_MERC_EGYPTIAN",
        200,
        220,
        area(Province.EGYPT),
        [],
        20,
    ],
    [
        Unit.MAMLUK_HEAVY_CAVALRY,
        "TXT_KEY_MERC_EGYPTIAN",
        220,
        240,
        area(Province.EGYPT),
        [],
        20,
    ],
    [
        Unit.MAMLUK_HEAVY_CAVALRY,
        "TXT_KEY_MERC_EGYPTIAN",
        240,
        260,
        area(Province.EGYPT),
        [],
        20,
    ],
    [
        Unit.MAMLUK_HEAVY_CAVALRY,
        "TXT_KEY_MERC_EGYPTIAN",
        260,
        280,
        area(Province.EGYPT),
        [],
        20,
    ],
    [
        Unit.MAMLUK_HEAVY_CAVALRY,
        "TXT_KEY_MERC_EGYPTIAN",
        280,
        300,
        area(Province.EGYPT),
        [],
        20,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        160,
        170,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        10,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        170,
        180,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        10,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        180,
        190,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        15,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        190,
        200,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        15,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        200,
        210,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        10,
    ],
    [
        Unit.SOUTH_SLAV_VLASTELA,
        "TXT_KEY_MERC_BALKAN",
        210,
        217,
        area(Province.SERBIA, Province.BOSNIA, Province.BANAT, Province.SLAVONIA, Province.DALMATIA),
        [],
        10,
    ],
    [
        Unit.BOHEMIAN_WAR_WAGON,
        "TXT_KEY_MERC_BOHEMIAN",
        200,
        220,
        area(Province.BOHEMIA, Province.MORAVIA),
        [],
        20,
    ],
    [
        Unit.BOHEMIAN_WAR_WAGON,
        "TXT_KEY_MERC_BOHEMIAN",
        220,
        240,
        area(Province.BOHEMIA, Province.MORAVIA),
        [],
        20,
    ],
    [
        Unit.BOHEMIAN_WAR_WAGON,
        "TXT_KEY_MERC_BOHEMIAN",
        240,
        260,
        area(Province.BOHEMIA, Province.MORAVIA),
        [],
        20,
    ],
    [
        Unit.BOHEMIAN_WAR_WAGON,
        "TXT_KEY_MERC_BOHEMIAN",
        260,
        280,
        area(Province.BOHEMIA, Province.MORAVIA),
        [],
        20,
    ],
    [
        Unit.BOHEMIAN_WAR_WAGON,
        "TXT_KEY_MERC_BOHEMIAN",
        280,
        300,
        area(Province.BOHEMIA, Province.MORAVIA),
        [],
        20,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        188,
        198,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        10,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        198,
        208,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        10,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        208,
        218,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        15,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        218,
        228,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        15,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        228,
        238,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        15,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        238,
        248,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        10,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        248,
        258,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        10,
    ],
    [
        Unit.LOMBARD_HEAVY_FOOTMAN,
        "TXT_KEY_MERC_ITALIAN",
        258,
        267,
        area(Province.LOMBARDY, Province.VERONA, Province.TUSCANY, Province.LIGURIA),
        [],
        10,
    ],
    [
        Unit.CRIMEAN_TATAR_RIDER,
        "TXT_KEY_MERC_CRIMEAN",
        250,
        280,
        area(Province.CRIMEA),
        [],
        10,
    ],
    [
        Unit.CRIMEAN_TATAR_RIDER,
        "TXT_KEY_MERC_CRIMEAN",
        280,
        310,
        area(Province.CRIMEA),
        [],
        10,
    ],
    [
        Unit.CRIMEAN_TATAR_RIDER,
        "TXT_KEY_MERC_CRIMEAN",
        310,
        340,
        area(Province.CRIMEA),
        [],
        10,
    ],
    [
        Unit.CRIMEAN_TATAR_RIDER,
        "TXT_KEY_MERC_CRIMEAN",
        340,
        370,
        area(Province.CRIMEA),
        [],
        10,
    ],
    [
        Unit.CRIMEAN_TATAR_RIDER,
        "TXT_KEY_MERC_CRIMEAN",
        370,
        400,
        area(Province.CRIMEA),
        [],
        10,
    ],
]

### A few Parameters for Mercs only:
# Promotions and their odds, advanced promotions have very low probability, leader-tied promotions, commando, navigation and cargo capacity don't appear
# combat 1 - 5, cover (vs archer), shock (vs heavy infantry), pinch, formation (vs heavy horse), charge (vs siege), ambush (vs light cav), feint (vs polearm), amphibious, march (movement heal), medic 1-2,
# guerilla (hill defense) 1-3, woodsman 1-3, city raider 1-3, garrison 1-3, drill 1-4, barrage (collateral) 1-3, accuracy (more bombard), flanking (vs siege) 1-2, sentry (vision), mobility (movement),
# navigation 1-2, cargo, leader, leadership (more XP), tactic (withdraw), commando (enemy roads), combat 6, morale (movement), medic 3, merc
lPromotionOdds = [
    100,
    80,
    40,
    10,
    5,
    50,
    50,
    40,
    60,
    40,
    20,
    50,
    20,
    10,
    30,
    20,
    50,
    30,
    10,
    50,
    30,
    10,
    80,
    40,
    10,
    60,
    30,
    10,
    60,
    40,
    10,
    5,
    60,
    40,
    10,
    60,
    50,
    30,
    20,
    40,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
    0,
]
# The way promotions would affect the cost of the mercenary (percentage wise)
lPromotionCost = [
    15,
    20,
    25,
    30,
    35,
    25,
    25,
    25,
    25,
    25,
    25,
    25,
    35,
    50,
    30,
    40,
    15,
    20,
    30,
    15,
    20,
    30,
    20,
    30,
    40,
    20,
    30,
    40,
    15,
    20,
    25,
    30,
    10,
    15,
    20,
    20,
    20,
    25,
    10,
    25,
    20,
    25,
    10,
    80,
    60,
    50,
    50,
    40,
    40,
    50,
    0,
    0,
]
iNumTotalMercPromotions = 40  # without navigation 1-2, cargo, commando and leader-tied promotions - those are unnecessary here (unavailable as base promotions for all mercs)
iNumPromotionsSoftCap = 3  # can get more promotions if you get a high promotion (i.e. combat 5), but overall it should be unlikely
iNumPromotionIterations = 4  # how many attemps shall we make to add promotion (the bigger the number, the more likely it is for a unit to have at least iNumPromotionsSoftCap promotions)

# 3MiroUP: set the merc cost modifiers here
lMercCostModifier = (
    150,  # Byzantium
    120,  # Frankia
    100,  # Arabia
    100,  # Bulgaria
    100,  # Cordoba
    100,  # Venecia
    100,  # Burgundy
    110,  # Germany
    100,  # Novgorod
    100,  # Norway
    100,  # Kiev
    100,  # Hungary
    100,  # Spain
    100,  # Denmark
    100,  # Scotland
    100,  # Poland
    50,  # Genoa
    100,  # Morocco
    100,  # England
    100,  # Portugal
    100,  # Aragon
    100,  # Sweden
    100,  # Prussia
    100,  # Lithuania
    100,  # Austria
    100,  # Turkey
    100,  # Moscow
    100,  # Dutch
    0,  # Pope
    0,
    0,
    0,
    0,
    0,
)


lGlobalPool = []
lHiredBy = []


def getMercLists():
    global lGlobalPool
    global lHiredBy
    lGlobalPool = data.lMercGlobalPool
    lHiredBy = data.lMercsHiredBy


def setMercLists():
    data.lMercGlobalPool = lGlobalPool
    data.lMercsHiredBy = lHiredBy


def getMercGlobalPool():
    return data.lMercGlobalPool


def setMercGlobalPool(lNewPool):
    data.lMercGlobalPool = lNewPool


def getMercHiredBy():
    return data.lMercsHiredBy


def setMercHiredBy(lNewList):
    data.lMercsHiredBy = lNewList


def rendomizeMercProvinces(iGameTurn):
    if iGameTurn % 2 == rand(2):
        iHuman = gc.getGame().getActivePlayer()
        lHumanProvinces = getOwnedProvinces(iHuman)
        iMercsLeft = 0
        for lMerc in lGlobalPool[:]:  # HHG: copy (removing while looping skipped the next merc)
            if percentage_chance(lMercList[lMerc[0]][6] / 2, strict=True):
                lGlobalPool.remove(lMerc)
                if lMerc[4] in lHumanProvinces:
                    message(iHuman, text("TXT_KEY_MERC_NEW_MERC_MOVING"), color=MessageData.LIME)
                iMercsLeft += 1
                if iMercsLeft > 1:
                    # don't let too many mercs leave the pool
                    return


def setPrereqConsistentPromotions(lPromotions):
    bPass = False
    while not bPass:
        bPass = True
        for iPromotion in lPromotions:
            pPromotionInfo = gc.getPromotionInfo(iPromotion)
            iPrereq = pPromotionInfo.getPrereqOrPromotion1()
            if iPrereq != -1 and iPrereq not in lPromotions:
                lPromotions.append(iPrereq)
                bPass = False
            iPrereq = pPromotionInfo.getPrereqOrPromotion2()
            if iPrereq != -1 and iPrereq not in lPromotions:
                lPromotions.append(iPrereq)
                bPass = False
    return lPromotions


def addNewMerc(iMerc):
    # this processes the available promotions
    lMercInfo = lMercList[iMerc]
    iMercType = lMercInfo[0]

    # get the promotions
    iNumPromotions = 0
    lPromotions = []
    iIterations = (
        0  # limit the number of iterations so we can have mercs with only a few promotions
    )
    while iNumPromotions < iNumPromotionsSoftCap and iIterations < iNumPromotionIterations:
        iPromotion = rand(iNumTotalMercPromotions)
        if isPromotionValid(iPromotion, iMercType, False):
            if iPromotion not in lPromotions and percentage_chance(
                lPromotionOdds[iPromotion], strict=True
            ):
                lPromotions.append(iPromotion)
                lPromotions = setPrereqConsistentPromotions(lPromotions)
                iNumPromotions = len(lPromotions)
        iIterations += 1
    # add the default (free) promotions for the given unit type
    for iPromotion in range(len(Promotion) - 1):
        if gc.getUnitInfo(iMercType).getFreePromotions(iPromotion):
            if iPromotion not in lPromotions:
                lPromotions.append(iPromotion)

    (iPurchaseCost, iUpkeepCost) = getCost(iMerc, lPromotions)
    iCurrentProvince = choice(lMercInfo[4])

    # Absinthe: different message for the human player for the various cases
    iHuman = gc.getGame().getActivePlayer()
    pHuman = gc.getPlayer(iHuman)
    ProvMessage = False
    if pHuman.getProvinceCityCount(iCurrentProvince) > 0:
        # Absinthe: different message if the mercenaries don't like the player's state religion
        iStateReligion = pHuman.getStateReligion()
        if iStateReligion in lMercList[iMerc][5]:
            szProvName = "TXT_KEY_PROVINCE_NAME_%i" % iCurrentProvince
            szCurrentProvince = text(szProvName)
            message(
                iHuman,
                text("TXT_KEY_MERC_NEW_MERC_AVAILABLE")
                + " "
                + szCurrentProvince
                + text("TXT_KEY_MERC_NEW_MERC_RELIGION"),
                color=MessageData.LIME,
            )
        else:
            # Absinthe: normal message
            for city in cities.owner(iHuman).entities():
                if city.getProvince() == iCurrentProvince:
                    if city.getCultureLevel() >= 2:
                        szProvName = "TXT_KEY_PROVINCE_NAME_%i" % iCurrentProvince
                        szCurrentProvince = text(szProvName)
                        message(
                            iHuman,
                            text("TXT_KEY_MERC_NEW_MERC_AVAILABLE")
                            + " "
                            + szCurrentProvince
                            + "!",
                            color=MessageData.LIME,
                        )
                        ProvMessage = True
                        break
            # Absinthe: different message if the player doesn't have enough culture in the province
            if not ProvMessage:
                szProvName = "TXT_KEY_PROVINCE_NAME_%i" % iCurrentProvince
                szCurrentProvince = text(szProvName)
                message(
                    iHuman,
                    text("TXT_KEY_MERC_NEW_MERC_AVAILABLE")
                    + " "
                    + szCurrentProvince
                    + text("TXT_KEY_MERC_NEW_MERC_CULTURE"),
                    color=MessageData.LIME,
                )

    # add the merc, keep the merc index, costs and promotions
    lGlobalPool.append([iMerc, lPromotions, iPurchaseCost, iUpkeepCost, iCurrentProvince])


def processNewMercs(iGameTurn):
    # add new mercs to the pool

    potentialMercs = []
    alreadyAvailableMercs = []
    for iI in range(len(lGlobalPool)):
        alreadyAvailableMercs.append(lGlobalPool[iI][0])

    for iMerc in range(len(lMercList)):
        if (
            lHiredBy[iMerc] == -1
            and iMerc not in alreadyAvailableMercs
            and iGameTurn >= lMercList[iMerc][2]
            and iGameTurn <= lMercList[iMerc][3]
        ):
            potentialMercs.append(iMerc)

    iNumPotentialMercs = len(potentialMercs)
    if iNumPotentialMercs == 0:
        return
    # if there are mercs to be potentially added
    iStart = rand(iNumPotentialMercs)
    for iOffset in range(iNumPotentialMercs):
        iMerc = potentialMercs[(iOffset + iStart) % iNumPotentialMercs]
        if percentage_chance(lMercList[iMerc][6], strict=True):
            addNewMerc(iMerc)


@handler("EndGameTurn")
def doMercsTurn(iGameTurn):
    # this is called at the end of the game turn
    # thus the AI gets the advantage to make the Merc "decision" with the most up-to-date political data and they can get the mercs instantly
    # the Human gets the advantage to get the first pick at the available mercs

    getMercLists()  # load the current mercenary pool
    iHuman = gc.getGame().getActivePlayer()

    # for lMerc in lGlobalPool:

    # Go through each of the players and deduct their mercenary maintenance amount from their gold (round up)
    for iPlayer in civilizations().majors().filter(lambda c: c.id != Civ.POPE).ids():  # HHG: was main() (playable civs only)
        pPlayer = gc.getPlayer(iPlayer)
        if pPlayer.isAlive():
            if (
                pPlayer.getCommercePercent(CommerceTypes.COMMERCE_GOLD) == 100
                and pPlayer.getGold()
                < (pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN) + 99)
                / 100
            ):
                # not enough gold to pay the mercs, they will randomly desert you
                desertMercs(iPlayer)

            # Absinthe: added the subtraction directly in the inflated cost calculations in the .dll, so this is now redundant
            # pPlayer.setGold(pPlayer.getGold()-(pPlayer.getPicklefreeParameter( iMercCostPerTurn )+99)/100 )
            # TODO: AI
            if iPlayer != iHuman:
                processMercAI(iPlayer)

    rendomizeMercProvinces(iGameTurn)  # some mercs may leave

    processNewMercs(iGameTurn)  # add new Merc to the pool
    processNewMercs(iGameTurn)  # can add up to 2 mercs per turn

    ### DEBUG - start
    # addNewMerc( 12 )
    # addNewMerc( 76 )
    ### DEBUG - end

    setMercLists()  # save the potentially modified merc list (this allows for pickle read/write only once per turn)


def desertMercs(iPlayer):
    message(iPlayer, text("TXT_KEY_MERC_NEW_MERC_DESERTERS"), color=MessageData.LIGHT_RED)

    # HHG: random mercs desert until the rest are affordable (was: all of them); r1282 computed this test but never
    # used it, the caller's comment says "they will randomly desert you"
    pPlayer = gc.getPlayer(iPlayer)
    while True:
        lHiredMercs = units.owner(iPlayer).mercenaries().entities()
        if lHiredMercs:
            fireMerc(choice(lHiredMercs))
            if (
                pPlayer.getGold()
                >= (pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN) + 99) / 100
            ):
                break
        else:
            break


@handler("cityBuilt")
def onCityBuilt(pCity):
    # Absinthe: if there are mercs available in the new city's province, interface message about it to the human player
    iCiv = pCity.getOwner()
    iProvince = pCity.getProvince()
    getMercLists()  # load the current mercenary pool
    for lMerc in lGlobalPool:
        if lMerc[4] == iProvince:
            if iCiv == human():
                message(
                    iCiv,
                    text("TXT_KEY_MERC_AVAILABLE_NEAR_NEW_CITY", pCity.getName()),
                    button=ArtFileMgr.getInterfaceArtInfo("INTERFACE_MERCENARY_ICON").getPath(),
                    color=MessageData.LIME,
                    location=pCity,
                )
                break


@handler("unitPromoted")
def onUnitPromoted(pUnit, iNewPromotion):
    # This method will redraw the main interface once a unit is promoted. This way the
    # gold/turn information will be updated.
    iMerc = pUnit.getMercID()
    if iMerc > -1:
        # redraw the main screen to update the upkeep info
        CyInterface().setDirty(InterfaceDirtyBits.GameData_DIRTY_BIT, True)

        lPromotionList = []
        # almost all promotions are available through experience, so this is not only for the otherwise used iNumTotalMercPromotions
        for iPromotion in range(len(Promotion) - 1):
            if pUnit.isHasPromotion(iPromotion):
                lPromotionList.append(iPromotion)
        if iNewPromotion not in lPromotionList:
            lPromotionList.append(iNewPromotion)

        # get the new cost for this unit
        iOwner = pUnit.getOwner()
        iOldUpkeep = pUnit.getMercUpkeep()
        dummy, iNewUpkeep = getCost(iMerc, lPromotionList)
        iNewUpkeep = getModifiedCostPerPlayer(iNewUpkeep, iOwner)

        pUnit.setMercUpkeep(iNewUpkeep)

        pPlayer = gc.getPlayer(iOwner)
        pPlayer.setPicklefreeParameter(
            SpecialParameter.MERCENARY_COST_PER_TURN,
            max(
                0,
                pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN)
                - iOldUpkeep
                + iNewUpkeep,
            ),
        )


@handler("unitKilled")
def onUnitKilled(pUnit, iAttacker):
    # This method will remove a mercenary unit from the game if it is killed
    iMerc = pUnit.getMercID()

    if iMerc > -1:
        lHiredByList = getMercHiredBy()
        if lHiredByList[iMerc] == -1:  # merc was fired, then don't remove permanently
            return
        # unit is gone
        pPlayer = gc.getPlayer(pUnit.getOwner())
        pPlayer.setPicklefreeParameter(
            SpecialParameter.MERCENARY_COST_PER_TURN,
            max(
                0,
                pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN)
                - pUnit.getMercUpkeep(),
            ),
        )

        lHiredByList = getMercHiredBy()
        # remove the merc permanently
        lHiredByList[iMerc] = -2
        setMercHiredBy(lHiredByList)


@handler("unitLost")
def onUnitLost(pUnit):
    # This method will remove a mercenary unit from the game if it is lost
    # this gets called on lost and on upgrade, check to remove the merc if it has not been upgraded?
    iMerc = pUnit.getMercID()

    if iMerc > -1:
        # is a merc, check to see if it has just been killed
        lHiredByList = getMercHiredBy()
        if lHiredByList[iMerc] < 0:
            # unit has just been killed and onUnitKilled has been called or fired (-1 and -2)
            return

        # check to see if it has been replaced by an upgraded (promoted) version of it
        # Get the list of units for the player
        iPlayer = pUnit.getOwner()

        # unit is gone
        pPlayer = gc.getPlayer(iPlayer)
        pPlayer.setPicklefreeParameter(
            SpecialParameter.MERCENARY_COST_PER_TURN,
            max(
                0,
                pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN)
                - pUnit.getMercUpkeep(),
            ),
        )

        # remove the merc (presumably disbanded here)
        lHiredByList[iMerc] = -1
        setMercHiredBy(lHiredByList)


def processMercAI(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    if pPlayer.isHuman() or pPlayer.isBarbarian() or iPlayer == Civ.POPE:
        return

    iWarValue = 0  # compute the total number of wars being fought at the moment

    teamPlayer = gc.getTeam(pPlayer.getTeam())
    for iOponent in civilizations().drop(Civ.BARBARIAN).ids():
        # HHG: living enemies only (the war state with a destroyed civ is never cleared)
        if gc.getPlayer(iOponent).isAlive() and teamPlayer.isAtWar(gc.getPlayer(iOponent).getTeam()):
            iWarValue += 1
            if iOponent <= Civ.POPE:
                iWarValue += 3

    # decide to hire or fire mercs
    # if we are at peace or have only a small war, then we can keep the merc if the expense is trivial
    # otherwise we should get rid of some mercs
    # we should also fire mercs if we spend too much

    bFire = False

    iGold = pPlayer.getGold()
    iUpkeep = pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN)

    if 100 * iGold < iUpkeep:
        # can't afford mercs, fire someone
        bFire = True
    elif iWarValue < 4 and 50 * iGold < iUpkeep:
        # mercs cost > 1/2 of our gold
        bFire = True
    elif iWarValue < 2 and 20 * iGold < iUpkeep:
        bFire = True

    if bFire:
        # the AI fires a Merc
        FireMercAI(iPlayer)

        # make sure we can affort the mercs that we keep
        while pPlayer.getPicklefreeParameter(
            SpecialParameter.MERCENARY_COST_PER_TURN
        ) > 0 and 100 * pPlayer.getGold() < pPlayer.getPicklefreeParameter(
            SpecialParameter.MERCENARY_COST_PER_TURN
        ):
            playerMakeUpkeepSane(pPlayer.getID())
            if not FireMercAI(iPlayer):
                break  # HHG: nobody left to fire - the loop never ended (game hang)
        return

    if iWarValue > 0:
        # we have to be at war to hire
        iOdds = civilization(iPlayer).misc.hire_mercenary_threshold
        if iWarValue < 2:
            iOdds *= 2  # small wars are hardly worth the trouble
        elif iWarValue > 4:  # large war
            iOdds /= 2

        if percentage_chance(iOdds, strict=True, reverse=True):
            HireMercAI(iPlayer)


def FireMercAI(iPlayer):
    iGameTurn = turn()
    lMercs = units.owner(iPlayer).mercenaries().entities()

    if lMercs:
        # we have mercs, so fire someone
        lMercValue = []  # estimate how "valuable" the merc is (high value is bad)
        for pUnit in lMercs:
            iValue = pUnit.getMercUpkeep()
            pPlot = gc.getMap().plot(pUnit.getX(), pUnit.getY())
            if pPlot.isCity():
                if pPlot.getPlotCity().getOwner() == iPlayer:
                    # keep the city defenders
                    iDefenders = getNumDefendersAtPlot(pPlot)
                    if iDefenders < 2:
                        iValue /= 100
                    elif iDefenders < 4:
                        iValue /= 2

            if iGameTurn > lMercList[pUnit.getMercID()][3]:
                # obsolete units
                iValue *= 2
            if iGameTurn > lMercList[pUnit.getMercID()][3] + 100:
                # really obsolete units
                iValue *= 5
            lMercValue.append(max(1, iValue))  # HHG: was iValue; upkeep < 100 / 100 = 0 left all values 0, nobody fired

        iSum = 0
        for iTempValue in lMercValue:
            iSum += iTempValue

        iFireRand = rand(iSum)
        for iI in range(len(lMercValue)):
            iFireRand -= lMercValue[iI]
            if iFireRand < 0:
                fireMerc(lMercs[iI])
                return True  # HHG: tells the upkeep loop that someone was fired
    return False  # HHG


def HireMercAI(iPlayer):
    # decide which mercenary to hire
    lCanHireMercs = []
    pPlayer = gc.getPlayer(iPlayer)
    lPlayerProvinces = getCulturedProvinces(iPlayer)
    iGold = pPlayer.getGold()
    iStateReligion = pPlayer.getStateReligion()
    for lMerc in lGlobalPool:
        iMercTotalCost = getModifiedCostPerPlayer(lMerc[2] + (lMerc[3] + 99) / 100, iPlayer)
        if (
            iGold > iMercTotalCost
            and iStateReligion not in lMercList[lMerc[0]][5]
            and lMerc[4] in lPlayerProvinces
        ):
            lCanHireMercs.append(lMerc)

    if lCanHireMercs:
        hireMerc(choice(lCanHireMercs), iPlayer)
        getMercLists()


def getNumDefendersAtPlot(pPlot):
    iOwner = pPlot.getOwner()
    if iOwner < 0:
        return 0
    iNumUnits = pPlot.getNumUnits()
    iDefenders = 0
    for i in range(iNumUnits):
        if pPlot.getUnit(i).getOwner() == iOwner:
            iDefenders += 1
    return iDefenders


def getOwnedProvinces(iPlayer):
    lProvList = []  # all available cities that the Merc can appear in
    for city in cities.owner(iPlayer).entities():
        iProvince = city.getProvince()
        if iProvince not in lProvList:
            lProvList.append(iProvince)
    return lProvList


def getCulturedProvinces(iPlayer):
    lProvList = []  # all available cities that the Merc can appear in
    for city in cities.owner(iPlayer).entities():
        iProvince = city.getProvince()
        if iProvince not in lProvList and city.getCultureLevel() >= 2:
            lProvList.append(iProvince)
    return lProvList


def playerMakeUpkeepSane(iPlayer):
    pPlayer = gc.getPlayer(iPlayer)
    lMercs = units.owner(iPlayer).mercenaries().entities()

    iTotalUpkeep = 0
    for pUnit in lMercs:
        # iTotalUpkeep += getModifiedCostPerPlayer( pUnit.getMercUpkeep(), iPlayer )
        iTotalUpkeep += pUnit.getMercUpkeep()

    iSavedUpkeep = pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN)
    if iSavedUpkeep != iTotalUpkeep:
        pPlayer.setPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN, iTotalUpkeep)
        return False
    return True


def getCost(iMerc, lPromotions):
    # note that the upkeep is in the units of 100, i.e. iUpkeepCost = 100 means 1 gold
    lMercInfo = lMercList[iMerc]

    # compute cost
    iBaseCost = (
        30 + (85 * gc.getUnitInfo(lMercInfo[0]).getProductionCost()) / 100
    )  # note that this is the base production cost (between 30 and 200), without the civ-specific modifiers
    iPercentage = 0
    for iPromotion in lPromotions:
        iPercentage += lPromotionCost[iPromotion]
    iPromotionModifier = 100 + (iPercentage * 3) / 5  # in percentage
    iPurchaseCost = (iBaseCost * iPromotionModifier) / 100

    # 1 gold of upkeep for each 55 hammers in the unit's production cost
    # the minimum amount is 1,4 gold, the maximum is 4,5 gold for the base upkeep
    iUpkeepBaseCost = 85 + max(
        55, min((100 * gc.getUnitInfo(lMercInfo[0]).getProductionCost()) / 55, 365)
    )  # note that this is the base production cost (between 30 and 200), without the civ-specific modifiers
    iUpkeepPromotionModifier = 100 + (iPercentage * 2) / 5  # in percentage
    iUpkeepCost = (iUpkeepBaseCost * iUpkeepPromotionModifier) / 100

    return (iPurchaseCost, iUpkeepCost)


def getModifiedCostPerPlayer(iCost, iPlayer):
    # Absinthe: we need to make it sure this is modified only once for each mercenary on the mercenary screen
    # 			handled on the screen separately, this should be fine the way it is now
    # 3MiroUP: this function gets called:
    # 	- every time a merc is hired (pPlayer.initUnit) to set the upkeep
    # 	- every time a merc cost is considered
    # 	- every time a merc cost is to be displayed (in the merc screen)
    return (iCost * lMercCostModifier[iPlayer]) / 100


def hireMerc(lMerc, iPlayer):
    # the player would hire a merc
    lGlobalPool = getMercGlobalPool()
    lHiredByList = getMercHiredBy()
    iCost = getModifiedCostPerPlayer(lMerc[2], iPlayer)
    iUpkeep = getModifiedCostPerPlayer(lMerc[3], iPlayer)
    pPlayer = gc.getPlayer(iPlayer)
    if pPlayer.getGold() < iCost:
        return

    lCityList = []  # all available cities that the Merc can appear in
    for city in cities.owner(iPlayer).entities():
        if city.getProvince() == lMerc[4]:
            # Absinthe: note that naval mercs can appear in all coastal cities if we have enough culture in the province (at least one cultured enough city)
            iMercType = lMercList[lMerc[0]][0]
            if gc.getUnitInfo(iMercType).getDomainType() == 0:
                if city.isCoastal(1):
                    lCityList.append(city)
            # Absinthe: otherwise only in cities with enough culture
            else:
                if city.getCultureLevel() >= 2:
                    lCityList.append(city)

    if not lCityList:
        return

    pCity = choice(lCityList)

    iX = pCity.getX()
    iY = pCity.getY()

    # do the Gold
    pPlayer.setGold(pPlayer.getGold() - iCost)
    pPlayer.setPicklefreeParameter(
        SpecialParameter.MERCENARY_COST_PER_TURN,
        pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN) + iUpkeep,
    )

    # remove the merc from the global pool and set the "hired by" index
    lGlobalPool.remove(lMerc)
    lHiredByList[lMerc[0]] = iPlayer

    setMercGlobalPool(lGlobalPool)
    setMercHiredBy(lHiredByList)

    # message for the human player if another civ hired a merc which was also available for him/her
    iHuman = human()
    if iPlayer != iHuman:
        lHumanProvList = getOwnedProvinces(iHuman)
        if lMerc[4] in lHumanProvList:
            szProvName = "TXT_KEY_PROVINCE_NAME_%i" % lMerc[4]
            szCurrentProvince = text(szProvName)
            message(
                iHuman,
                text("TXT_KEY_MERC_HIRED_BY_SOMEONE", szCurrentProvince),
                color=MessageData.LIME,
            )

    # make the unit:
    pUnit = pPlayer.initUnit(
        lMercList[lMerc[0]][0], iX, iY, UnitAITypes.NO_UNITAI, DirectionTypes.DIRECTION_SOUTH
    )
    if lMercList[lMerc[0]][1] != "TXT_KEY_MERC_GENERIC":
        pUnit.setName(text(lMercList[lMerc[0]][1]))

    # add the promotions
    for iPromotion in lMerc[1]:
        pUnit.setHasPromotion(iPromotion, True)

    if not pUnit.isHasPromotion(Promotion.MERC):
        pUnit.setHasPromotion(Promotion.MERC, True)

    # set the MercID
    pUnit.setMercID(lMerc[0])

    # set the Upkeep
    pUnit.setMercUpkeep(iUpkeep)


def fireMerc(pMerc):
    # fires the merc unit pMerc (pointer to CyUnit)
    lHiredByList = getMercHiredBy()

    # get the Merc info
    iMerc = pMerc.getMercID()
    iUpkeep = pMerc.getMercUpkeep()
    if iMerc < 0:
        return

    # free the Merc for a new contract
    lHiredByList[iMerc] = -1
    setMercHiredBy(lHiredByList)

    # lower the upkeep
    pPlayer = gc.getPlayer(pMerc.getOwner())
    pPlayer.setPicklefreeParameter(
        SpecialParameter.MERCENARY_COST_PER_TURN,
        max(
            0,
            pPlayer.getPicklefreeParameter(SpecialParameter.MERCENARY_COST_PER_TURN) - iUpkeep,
        ),
    )

    pMerc.kill(0, -1)
