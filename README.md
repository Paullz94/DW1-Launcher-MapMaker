# DW1 Launcher & Map Maker

[Studio R42 preview and verification](docs/island/README.md) · [Build from the public Test 2 ZIP](tools/launcher/map_maker_bundle/README.md)

The download and instructions below describe the published Test 2 release.
Manage mod profiles and create maps for the US version of Digimon World on Windows 10 or 11 (64-bit). This is an unofficial fan project.

**[Download Test 2 for Windows x64 · 230 MiB](https://github.com/Paullz94/DW1-Launcher-MapMaker/releases/download/v1.0-test.2/DW1-Paired-Test-2.zip)**

[All releases](https://github.com/Paullz94/DW1-Launcher-MapMaker/releases) · [What's changed](CHANGELOG.md) · [Report a problem](https://github.com/Paullz94/DW1-Launcher-MapMaker/issues/new/choose)

![Launcher showing the Map Editor button next to Choose game](docs/images/launcher.png)

## First launch

1. Download [DW1-Paired-Test-2.zip](https://github.com/Paullz94/DW1-Launcher-MapMaker/releases/download/v1.0-test.2/DW1-Paired-Test-2.zip). GitHub's **Code → Download ZIP** contains the project files only.
2. Install the [Microsoft Visual C++ x64 Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe). Python is bundled.
3. Extract the entire archive to a new writable folder, for example `C:\Games\DW1`. Leave the folders beside the executables.
4. Open **DW1 Launcher.exe**. Click **Map Editor** to start Map Maker, or open `Map Maker\DW1MapMaker.exe` directly.
5. In **Game files**, choose your own US disc image (SLUS-01032). Keep the CUE and BIN files together. An extracted game folder also works for editing. The launcher may ask you to select the disc separately.

![Map Maker home with original and custom maps](docs/images/map-maker.png)

## From editor to launcher

Save an editable map as `.dw1map`. To play a supported custom map, connect it to an original map and choose **File → Export → Playable mod for Launcher**. In the launcher, select **Install mod**, open the exported `.dw1mod`, create a profile and enable the mod. Allow several minutes for the first game preparation.

[View the game setup screen](docs/images/game-files.png) · [Test coverage and limitations](CHANGELOG.md) · [Source and verification](tools/launcher/map_maker_bundle/README.md)

## Game files and support

Supply a legally obtained copy of the game. Keep disc images, BIOS files, saves and extracted game assets out of issues and pull requests. Share only content you have permission to distribute. Third-party notices are included in the Windows package.

This project is independent of the owners of Digimon, Digimon World and PlayStation.
