# VerseMFD for Loupedeck

Live Star Citizen keys, dials, telemetry-driven state icons, and 14-state Auto Follow pages for Loupedeck CT, Live, Live S, Razer Stream Controller, and Razer Stream Controller X on Windows (Logi Plugin Service 6.4+ / VerseMFD 1.0.9+).

## Features

- **Native Live Rendering:** Every key and dial is rendered live by VerseMFD in your chosen VerseMFD theme, full-bleed with no Loupedeck text overlay clutter.
- **Telemetry-Driven Dynamic State Icons:** Action buttons set to **Icon → Auto** automatically swap icons with live ship telemetry (landing gear down/up/moving, lights on/off, doors open/closed, locks locked/unlocked, VTOL, transformation, power systems, master mode, quantum state, flight assists, gimbals, and more) while keeping numeric/bar telemetry tiles clean. Includes a curated bundle of Lucide, Material Design Icons, and Font Awesome Free SVGs (`icons-bundle.json`) also selectable in Loupedeck's Action Editor.
- **14-State Offset-Aware Auto Follow (All 5 Loupedeck CT-Family Profiles):** All 16 touch pages in each device `.lp5` profile work as a circular swipeable deck covering every Star Citizen player state — **Diagnostics/Menu**, **On Foot (Personal)**, **EVA**, **Ground vehicle**, **Turret**, **Crew (Ship systems)**, **Pre-flight (Landed)**, **In Flight**, **Combat**, **Navigation (Quantum)**, **Scanning**, **Mining**, **Salvage**, and **Cargo/Refuel** (plus **Flight assists** and **Contracts**).
  - Swipe manually at any time — when your game state changes while Auto Follow is on, the circular offset aligns to whichever physical page you are currently viewing (zero drift).
  - Toggle **Auto Follow ↔ Manual** directly on hardware (Dial 2 push on 2- and 6-dial decks, Square 1 on CT, or bottom-right key on Razer Stream Controller X).
  - Physical round buttons jump the current page straight to key roles (4 quick jumps on Live S; 8 quick jumps on CT, Live, and Razer Stream Controller).
- **Smooth, Backlog-Free Dials:** Dial rotations are normalized to 1 step per click and coalesced to match Star Citizen's action cadence (~320 ms), preventing encoder-acceleration queues and unprompted dial overlay popups.

## Installation

This integration consists of two parts:
- **VerseMFD Module** (100% open-source JS/JSON/SVG — installed via VerseMFD Marketplace)
- **Loupedeck Companion Plugin & Device Profiles** (`VerseMFDLoupedeck.lplug4` and `.lp5` profiles — installed via the **Logi Marketplace** or [GitHub Releases](https://github.com/bradsour/VerseMFD_Loupedeck/releases))

1. Install [VerseMFD](https://apps.microsoft.com/detail/9nm4m4d0r6m6) and launch it once.
2. Add the **Loupedeck** module from VerseMFD's **Marketplace / Add-ons** tab (or copy `module.json`, `main.js`, `icons-bundle.json`, `auto-pages.json`, `icon.svg`, `LICENSE`, and `README.md` into your VerseMFD `modules\loupedeck` folder).
3. Enable **Loupedeck** in VerseMFD's **Add-ons** tab and grant the requested `link`, `draw`, `telemetry`, `actions`, and `keys` permissions.
4. Install the **VerseMFD** companion plugin from the **Logi Marketplace** inside Loupedeck / Logi Options+ (or download `VerseMFDLoupedeck.lplug4` from [GitHub Releases](https://github.com/bradsour/VerseMFD_Loupedeck/releases) and double-click it to install).
5. **Import the profile for your device:** Download your device's `.lp5` profile from the **Logi Marketplace** (or [GitHub Releases](https://github.com/bradsour/VerseMFD_Loupedeck/releases)), import it in Loupedeck's profile menu, and assign it to Star Citizen:

| Device | Profile file | Layout | Auto Follow toggle |
| --- | --- | --- | --- |
| **Loupedeck CT** | `VerseMFD-StarCitizen-CT.lp5` | 4×3 touch, 6 dials (2 pages), 8 round + 12 square | Dial 2 push or Square 1 |
| **Loupedeck Live** | `VerseMFD-StarCitizen-Live.lp5` | 4×3 touch, 6 dials (2 pages), 8 round | Dial 2 push |
| **Razer Stream Controller** | `VerseMFD-StarCitizen-RazerSC.lp5` | 4×3 touch, 6 dials (2 pages), 8 round | Dial 2 push |
| **Loupedeck Live S** | `VerseMFD-StarCitizen-LiveS.lp5` | 5×3 touch, 2 dials (4 pages), 4 round | Bottom dial push |
| **Razer Stream Controller X** | `VerseMFD-StarCitizen-RazerSCX.lp5` | 5×3 LCD keys | Bottom-right key (slot 15) |

   See [profiles/PROFILE.md](profiles/PROFILE.md) for the complete button and dial maps. *(Devices outside the `LoupedeckCtFamily` touch-screen lineup — such as Loupedeck Original/Plus and Logi MX Creative Console — are not supported by this plugin family.)*
6. Keep VerseMFD running with Star Citizen 5.0+ telemetry enabled.

## Manual Configuration

You can also assign individual **VerseMFD key** or **VerseMFD dial** actions to any Loupedeck profile:
1. In Loupedeck, open **Hide and show plugins** in the action panel and show **VerseMFD**.
2. Add a **VerseMFD key** or **VerseMFD dial**, configure its press/turn actions, telemetry display, label, icon (leave on **Auto** for dynamic state icons), and theme.

## Build from Source

Requires the .NET 10 SDK, Logi Plugin Service 6.4+, `LogiPluginTool` (`dotnet tool install --global LogiPluginTool`), Python 3.9+, and Node.js 20+.

```powershell
# Rebuild the curated icon bundle (reads shared icons from ../../icons)
python .\profiles\build_icons.py

# Rebuild auto-pages.json, profiles/PROFILE.md, and all 5 device .lp5 profiles in dist/
python .\profiles\build_profile.py

# Run module unit tests
node .\test\module.test.cjs

# Build, stage, pack, and verify dist/VerseMFDLoupedeck.lplug4
dotnet build .\plugin\VerseMFDLoupedeckPlugin.csproj -c Release
mkdir .\plugin\obj\package\metadata, .\plugin\obj\package\win, .\dist -Force | Out-Null
copy .\plugin\metadata\* .\plugin\obj\package\metadata\ -Force
copy .\plugin\bin\Release\net10.0\VerseMFDLoupedeckPlugin.dll, .\plugin\bin\Release\net10.0\VerseMFDLoupedeckPlugin.deps.json .\plugin\obj\package\win\ -Force
logiplugintool pack .\plugin\obj\package .\dist\VerseMFDLoupedeck.lplug4
logiplugintool verify .\dist\VerseMFDLoupedeck.lplug4
```

## Credits & License

- Author: [bradsour](https://github.com/bradsour) — [VerseMFD_Loupedeck](https://github.com/bradsour/VerseMFD_Loupedeck)
- Module & companion plugin: MIT License ([LICENSE](LICENSE)), adapted from [VerseGuide's Stream Deck module](https://gitlab.com/verseguide/VerseMFD).
- Bundled icons in `icons-bundle.json`:
  - [Material Design Icons](https://pictogrammers.com/library/mdi/) by Pictogrammers — Apache License 2.0
  - [Font Awesome Free](https://fontawesome.com/) by Fonticons, Inc. — CC BY 4.0

Unofficial community integration. Not affiliated with or endorsed by Cloud Imperium, Logitech, or Loupedeck; Star Citizen, Logitech, and Loupedeck are trademarks of their respective owners.
