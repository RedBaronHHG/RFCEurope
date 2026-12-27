# RFCEurope Enhanced Edition (RFC3E)

This repository contains a fork of the mod `RFCEurope` for Civilization IV: Beyond the Sword, based on the popular Rhye's and Fall of Civilization mod.

This fork enhances the original mod with some changes:

- add [BUG Mod](https://forums.civfanatics.com/forums/civ4-bts-unaltered-gameplay-bug-bat-and-bull.268/) (v4.4)
- add [BULL Mod](https://sourceforge.net/projects/civ4bull/) (v1.2)
- add [Blue Marble](https://www.civfanatics.net/bluemarble/content/index.php) mod (v4.50)
- add [RFC DoC soundtrack](https://github.com/dguenms/DoC-Soundtrack/) for middle east civilizations
- v1.7.0: many bug fixes, faster turns, own goals for the 1200AD scenario, provinces and regions as XML data, a rebuilt Victory screen, a complete German translation and new French, Italian and Spanish translations
- v1.7.0-1: bug fixes (scenario trade routes, espionage settings after loading, independent cities near Rome and others), Byzantium's 1200AD unique power, and fixes from the Unofficial Patch 1.6 and Better BTS AI

More information about the original mod can be found on the [CivFanatics forum](https://forums.civfanatics.com/forums/rhyes-and-fall-europe.386/).

Check the file [`ChangeLog.txt`](ChangeLog.txt) for all modifications.

## ️⚙️ Installation

Download the zip archive `RFCEurope-1.7.0-1.zip` from the [release section](https://github.com/RedBaronHHG/RFCEurope/releases).

1. Unpack the zip archive into `My Games/Beyond the Sword/Mods/`, so that you get the folder `My Games/Beyond the Sword/Mods/RFCEurope`. The folder must be named exactly `RFCEurope`, without a version number.
2. If the Civilization IV install folder has no `Beyond the Sword/Mods/RFCEurope/Resource` folder yet, copy the folder `RFCEurope/Resource` there. The install folder is where Civilization IV itself is installed, for example:
   - CD/DVD: `C:/Program Files (x86)/Firaxis Games/Sid Meier's Civilization 4/Beyond the Sword/Mods/RFCEurope/Resource`
   - Steam: `steamapps/common/Sid Meier's Civilization IV Beyond the Sword/Beyond the Sword/Mods/RFCEurope/Resource`

   The game reads the interface theme from the install folder only: without it the game stops at launch with "GFC Error: failed to initialize the primary control theme".

   If an RFCEurope with its `Resource` folder is already there, this step is optional: copying `RFCEurope/Resource/Themes/Civ4/Civ4Theme_Common.thm` into it only switches the font to the better readable Tahoma.

Saves of 1.6.6 and 1.7.0 load in 1.7.0-1; saves made with 1.7.0-1 do not load in 1.6.6.

## Translations

The texts are available in English, French, German, Italian and Spanish. The French, Italian and Spanish texts of 1.7.0 were translated anew and have not yet been checked by native speakers: corrections are welcome in the forum.

## ⛏️ Development

All contribution are welcome!

To ensure that you follow the development workflow, please setup the pre-commit hooks:

```shell
pre-commit install
```

To interact with all existing Python modules, use the following command to populate the `PYTHONPATH` of your Python interpreter (relative to the project root):

```shell
export PYTHONPATH=$(./export-paths.sh)
```

The Python version used by the in-game interpreter is `2.4.1`.

## Acknowledgements

- [Dawn of Civilization:](https://github.com/dguenms/Dawn-of-Civilization) Some data structures and project logics are taken from this excellent mod!
