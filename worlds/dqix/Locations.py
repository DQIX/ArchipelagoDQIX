from typing import Dict

from BaseClasses import Location


class DQIXLocation(Location):
    game = "Dragon Quest IX"


all_locations_by_region: Dict[str, Dict[str, int]] = {
    "Angel Falls": {
        "Angel Falls - church": 1106,
        "Angel Falls - entrance": 1100,
        "Angel Falls - house A": 1101,
        "Angel Falls - inn": 1102,
        "Angel Falls - item shop": 1103,
        "Angel Falls - stable": 1104,
        "Angel Falls - mayor's house": 1105,
        "Angel Falls - Erinn's house": 1107,
        "Angel Falls - well": 1108,
        "Angel Falls - mayor's house L2": 1109,
        "Angel Falls - Erinn's house L2": 1110
    },
    "Hexagon": {
        "The Hexagon - entrance": 7100,
        "The Hexagon - L1": 7101,
        "The Hexagon - B1": 7102,
        "The Hexagon - B2": 7103,
        "The Hexagon - B1 (upper)": 7104
    },
    "Stornway": {
        "Stornway - church": 109,
        "Stornway - entrance": 100,
        "Stornway - house A": 103,
        "Stornway - weapon shop": 104,
        "Stornway - house B": 105,
        "Stornway - house C": 106,
        "Stornway - armour shop": 107,
        "Stornway - item shop": 108,
        "Stornway - cellar": 112,
        "Stornway - well": 110,
        "Stornway Castle - L1": 114,
        "Stornway Castle - B1 (SW Tower)": 115,
        "Stornway Castle - B1 (NW Tower)": 116,
        "Stornway Castle - L2 (NW Tower)": 117,
        "Stornway Castle - L2 (Throne Room)": 118,
        "Stornway Castle - L2 (Princess Room)": 119,
        "Stornway Castle - L3": 120,
        "Stornway Castle - Treasury": 121,
        "Stornway Castle - well": 123,
        "Stornway Castle - outside": 198,
        "Quester's Rest - Lobby 1": 50101,
        "Quester's Rest - Lounge 1": 50102
    },
    "Zere": {
        "Zere - church": 1202,
        "Zere - entrance": 1200,
        "Zere - Petra's house": 1201,
        "Zere - inn": 1203,
        "Zere - house": 1204,
        "Zere - house (cave)": 1205,
        "Zere - underground": 1206,
        "Zere - well": 1207
    },
    "Brigadoom": {
        "Brigadoom - entrance": 7301,
        "Brigadoom - North-Western Tower": 7302,
        "Brigadoom - B1": 7303,
        "Brigadoom - Eastern Tower": 7304,
        "Brigadoom - Western Tower": 7305,
        "Brigadoom - L2 (throne room)": 7306,
        "Brigadoom - L1 (princess's room)": 7307
    },
    "Coffinwell": {
        "Coffinwell - church": 1307,
        "Coffinwell - entrance": 1300,
        "Coffinwell - inn": 1301,
        "Coffinwell - house above inn": 1302,
        "Coffinwell - house": 1303,
        "Coffinwell - house B": 1304,
        "Coffinwell - house B L2": 1305,
        "Coffinwell - weapon/armour shop": 1306,
        "Coffinwell - house C": 1308,
        "Coffinwell - mayor's house": 1309,
        "Coffinwell - mayor's house L2": 1310,
        "Coffinwell - Phlegming's house": 1311,
        "Coffinwell - Phlegming's lab": 1312,
        "Coffinwell - well": 1313
    },
    "Quarantomb": {
        "Quarantomb - entrance": 7400,
        "Quarantomb - L1": 7401,
        "Quarantomb - L1 (inside)": 7402,
        "Quarantomb - B1": 7403
    },
    "Alltrades Abbey": {
        "Alltrades Abbey - church": 4201,
        "Alltrades Abbey - entrance": 4200,
        "Alltrades Abbey - inn": 4202
    },
    "Tower of Trades": {
        "Tower of Trades - entrance": 9000,
        "Tower of Trades - L1": 9001,
        "Tower of Trades - L2": 9002,
        "Tower of Trades - L3": 9003,
        "Tower of Trades - L4": 9004,
        "Tower of Trades - L5": 9005,
        "Tower of Trades - L6": 9006,
        "Tower of Trades - L7": 9007,
        "Tower of Trades - ???": 9008
    },
    "Porth Llaffan": {
        "Porth Llaffan - church": 1506,
        "Porth Llaffan - entrance": 1500,
        "Porth Llaffan - inn": 1501,
        "Porth Llaffan - Jona's house": 1502,
        "Porth Llaffan - item shop": 1503,
        "Porth Llaffan - weapon/armour shop": 1504,
        "Porth Llaffan - mayor's house": 1505
    },
    "Tywll Cave": {
        "Tywll Cave": 7601,
        "Tywll Cave - L1": 7602,
        "Tywll Cave - L1 (cave)": 7603,
        "Tywll Cave - L2": 7604,
        "Tywll Cave - L2 (part 2)": 7605
    },
    "Slurry Quay": {
        "Slurry Quay - church": 5801,
        "Slurry Quay": 5800
    },
    "Dourbridge": {
        "Dourbridge": 1800,
        "Dourbridge - house A": 1801,
        "Dourbridge - house B": 1802,
        "Dourbridge - north house": 1803,
        "Dourbridge - bar": 1804,
        "Dourbridge - item shop": 1805,
        "Dourbridge - inn": 1806,
        "Dourbridge - tent": 1807,
        "Dourbridge - secret shop": 1808
    },
    "Heights of Loneliness": {
        "Heights of Loneliness - entrance": 7700,
        "Heights of Loneliness - L1": 7701,
        "Heights of Loneliness - L2": 7702,
        "Heights of Loneliness - L3": 7703,
        "Heights of Loneliness - L4": 7704,
        "Heights of Loneliness - L5": 7705,
        "Heights of Loneliness - L6": 7706,
        "Heights of Loneliness - L7": 7707,
        "Heights of Loneliness - L7 (outside)": 7709
    },
    "Zere Rocks": {
        "Zere Rocks - entrance": 1700,
        "Zere Rocks - house": 1701,
        "Zere Rocks - house (cave)": 1705,
        "Zere Rocks - underground": 1706
    },
    "Bloomingdale": {
        "Bloomingdale - church": 1903,
        "Bloomingdale - entrance": 1900,
        "Bloomingdale - mayor's house": 1901,
        "Bloomingdale - armour shop": 1902,
        "Bloomingdale - Bloome mansion": 1904,
        "Bloomingdale - Bloome mansion L2": 1905,
        "Bloomingdale - Bloome mansion courtyard": 1906,
        "Bloomingdale - house": 1907,
        "Bloomingdale - house B": 1908,
        "Bloomingdale - inn": 1909,
        "Bloomingdale - inn L2": 1910,
        "Bloomingdale - inn B1": 1911,
        "Bloomingdale - well": 1914
    },
    "Bad Cave": {
        "The Bad Cave - Entrance": 7900,
        "The Bad Cave - L1": 7901,
        "The Bad Cave - L1 (hideout)": 7902,
        "The Bad Cave - L1 (part 2)": 7903,
        "The Bad Cave - B1": 7904,
        "The Bad Cave - B2": 7905
    },
    "Ocean": {
        "On the Sea": 10000
    },
    "Ship": {
        "Ship - Deck": 5900,
        "Ship - Captain's Cabin": 5901,
        "Ship - Passenger Cabin": 5902,
        "Ship - Hold": 5903
    },
    "Gleeba": {
        "Gleeba - church": 216,
        "Gleeba - entrance": 200,
        "Mirage Mahal - roof": 201,
        "Mirage Mahal - L1": 202,
        "Mirage Mahal - L2": 205,
        "Mirage Mahal - L3": 207,
        "Gleeba - house A": 208,
        "Gleeba - house B": 209,
        "Gleeba - well": 210,
        "Gleeba - inn": 211,
        "Gleeba - inn L2": 212,
        "Gleeba - guard post": 213,
        "Gleeba - guard post L2": 214,
        "Mirage Mahal - well": 215,
        "Gleeba - dance hall": 219
    },
    "Plumbed Depths": {
        "The Plumbed Depths - B1": 7802,
        "The Plumbed Depths - B1 (second area)": 7803,
        "The Plumbed Depths - B1 (room)": 7804,
        "The Plumbed Depths - B2": 7805,
        "The Plumbed Depths - B3": 7806,
        "The Plumbed Depths - B1 (dungeon)": 7807,
        "The Plumbed Depths - B2 (graves)": 7808
    },
    "Batsureg": {
        "Batsureg - church": 2005,
        "Batsureg - entrance": 2000,
        "Batsureg - weapon/armour shop": 2001,
        "Batsureg - inn": 2002,
        "Batsureg - yurt A": 2003,
        "Batsureg - yurt B": 2004,
        "Batsureg - yurt C": 2006,
        "Batsureg - leader's tent": 2007,
        "Hunters' Yurts": 5600,
        "Hunters' Yurts - tent A": 5601,
        "Hunters' Yurts - tent B": 5602
    },
    "Gerzuun": {
        "Gerzuun - entrance": 8201,
        "Gerzuun - tent A": 8202,
        "Gerzuun - B1": 8203,
        "Gerzuun - tent B": 8204,
        "Gerzuun - well": 8205,
        "Gerzuun - tent C": 8206,
        "Gerzuun - Underground Passage": 8207,
        "Gerzuun - Underground Spring": 8208
    },
    "Swinedimpels Academy": {
        "Swinedimples Academy - church": 2104,
        "Swinedimples Academy - entrance": 2100,
        "Swinedimples Academy - L1 school hall": 2101,
        "Swinedimples Academy - L1 corridor": 2102,
        "Swinedimples Academy - L1": 2103,
        "Swinedimples Academy - L2": 2105,
        "Swinedimples Academy - L3": 2106,
        "Swinedimples Academy - Dorm. L1": 2107,
        "Swinedimples Academy - Dorm. L2": 2108,
        "Swinedimples Academy - Dorm. L3": 2109
    },
    "Old School": {
        "Swinedimples - The Old School, B1": 8301,
        "Swinedimples - The Old School, B2": 8302,
        "Swinedimples - The Old School, B2 (classroom)": 8303
    },
    "Wormwood Creek": {
        "Wormwood Creek - church": 2205,
        "Wormwood Creek - entrance": 2200,
        "Wormwood Creek - inn": 2201,
        "Wormwood Creek - weapon/armour shop": 2202,
        "Wormwood Creek - item shop": 2203,
        "Wormwood Creek - house": 2204
    },
    "Bowhole": {
        "The Bowhole - entrance": 8400,
        "The Bowhole - L1": 8401,
        "The Bowhole - B1": 8402,
        "The Bowhole - L1 (side room)": 8403,
        "The Bowhole - B2": 8404,
        "The Bowhole - B3": 8405,
        "The Bowhole - B4": 8406
    },
    "Upover": {
        "Upover - church": 2309,
        "Upover - entrance": 2300,
        "Upover - house A": 2301,
        "Upover - house B": 2302,
        "Upover - house C": 2303,
        "Upover - inn": 2304,
        "Upover - item shop": 2305,
        "Upover - weapon shop": 2306,
        "Upover - armour shop": 2307,
        "Upover - mayor's house": 2308,
        "Upover - underground passage": 2310,
        "Upover - cave": 2311
    },
    "Magmaroo": {
        "The Magmaroo - L1": 8602,
        "The Magmaroo - L1 (outside)": 8603,
        "The Magmaroo - L2": 8604,
        "The Magmaroo - L3": 8605,
        "The Magmaroo - L3 (outside)": 8606,
        "The Magmaroo - L3 (second cave)": 8607,
        "The Magmaroo - L4": 8608,
        "The Magmaroo - L5": 8609,
        "The Magmaroo - L5 (outside)": 8610,
        "The Magmaroo - L6": 8611,
        "The Magmaroo - Summit": 8612,
        "The Magmaroo - Greygnarl's Lair": 8613
    },
    "Goretress": {
        "Gortress": 5700,
        "Gortress - Cells": 5701,
        "Gortress - Watchtower, L1": 5702,
        "Gortress - Watchtower, L2": 5703,
        "Gortress - L1": 5704,
        "Gortress - L2": 5705,
        "Gortress - B1": 5706
    },
    "Gittingham Palace": {
        "Gittingham Palace - priest": 406,
        "Gittingham Palace": 400,
        "Gittingham Palace - L1 South": 401,
        "Gittingham Palace - L1 East": 402,
        "Gittingham Palace - L1 West": 403,
        "Gittingham Palace - L1 North": 404,
        "Gittingham Palace - L2 North": 405,
        "Gittingham Palace - L2": 407,
        "Gittingham Palace - L3": 408,
        "Gittingham Palace - L4": 409
    },
    "Oubliette": {
        "Oubliette - B1": 8701,
        "Oubliette - B2": 8702,
        "Oubliette - B3": 8703,
        "Oubliette - B4": 8704,
        "Oubliette - B5": 8705,
        "Oubliette - B6": 8706
    },
    "Realm of the Mighty - Initial": {
        "Realm of the Mighty - entrance": 4400,
        "Realm of the Mighty - L1": 4404,
        "Realm of the Mighty - B1": 4405,
        "Realm of the Mighty - B2": 4406,
        "Realm of the Mighty - L2": 4408,
        "Realm of the Mighty - L3": 4409,
        "Realm of the Mighty - L4": 4410,
    },
    "Realm of the Mighty - After Goreham-Hogg": {
        "Realm of the Mighty - L5": 4411,
        "Realm of the Mighty - L6": 4413,
        "Realm of the Mighty - L1 (right room)": 4412,
        "Realm of the Mighty - outside L6": 4401,
        "Realm of the Mighty - L8": 4414,
    },
    "Realm of the Mighty - After Hootingham-Gore": {
        "Realm of the Mighty - L8 (right corridor)": 4419,
        "Realm of the Mighty - outside L8": 4402,
        "Realm of the Mighty - red sphere": 4403,
        "Realm of the Mighty - L8 (left corridor)": 4416,
        "Realm of the Mighty - L9 (left room)": 4417,
        "Realm of the Mighty - L9 (right room)": 4418,
        "Realm of the Mighty - L10": 4420,
        "Realm of the Mighty - L11": 4421,
        "Palace of the Mighty": 4422,
    },
    "Realm of the Mighty - After Goresby-Purrvis": {
        "Palace of the Mighty, L1": 4423,
        "Palace of the Mighty, L2": 4424
    },
    "Observatory": {
        "Observatory (after attack) - church": 4506,
        "Observatory (after attack) L1-L2": 4501,
        "Observatory (after attack) L3": 4503,
        "Observatory (after attack) L4": 4504,
        "Observatory (after attack) L1": 4505,
        "Observatory (after attack) L2": 4507,
        "Observatory (after attack) L3 (interior)": 4509
    }
}

all_locations_dict = {k: v for sub_dict in all_locations_by_region.values() for k, v in sub_dict.items()}
