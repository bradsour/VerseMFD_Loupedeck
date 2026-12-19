# VerseMFD Star Citizen Loupedeck Profiles

All five Loupedeck CT-family devices are supported with 16 circular, offset-aware **Auto Follow** role pages:

| Device | Profile file | Touch grid | Dials | Quick buttons | Auto Follow toggle |
| --- | --- | --- | --- | --- | --- |
| **Loupedeck CT** | `VerseMFD-StarCitizen-CT.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round + 12 square | Dial 2 push or Square 1 |
| **Loupedeck Live** | `VerseMFD-StarCitizen-Live.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round | Dial 2 push |
| **Razer Stream Controller** | `VerseMFD-StarCitizen-RazerSC.lp5` | 4×3 (12) | 6 dials (2 pages) | 8 round | Dial 2 push |
| **Loupedeck Live S** | `VerseMFD-StarCitizen-LiveS.lp5` | 5×3 (15) | 2 dials (4 pages) | 4 round | Bottom dial push |
| **Razer Stream Controller X** | `VerseMFD-StarCitizen-RazerSCX.lp5` | 5×3 (15) | — | — | Bottom-right key (slot 15) |

## Offset-Aware Auto Follow

Swipe manually to any page at any time. `Bridge.cs` tracks which physical page is currently on screen, and whenever your Star Citizen player state changes while **Auto Follow** is enabled, the circular offset aligns to your current page so the screen you are looking at switches to the matching state layout with zero drift.

## Flight

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Speed | Heading | Altitude | Vertical speed | Hydrogen |
| Flight ready | Landing gear | Master mode | VTOL | Coupled |
| Speed limiter | G-safe | Boost reserve | Proximity | Operator mode |

## Pre-flight

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Flight ready | Ship power | Engines | Shields power | Weapons power |
| Landing gear | VTOL | Doors | Door locks | Ship lights |
| ATC request | Loading area | Starmap | Hydrogen | Quantum fuel |

## Flight assists

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| IFCS | Stability | ESP | Comstab | Gravity comp |
| Wind comp | Speed limiter | Speed limit + | Speed limit - | Throttle mode |
| G-safe | Coupled | Advanced HUD | Light amp | Reset peak G |

## Navigation

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Quantum mode | Quantum drive | Quantum spool | Calibration | Quantum fuel |
| Destination | Quantum ETA | Distance left | NAV mode | SCM mode |
| Starmap | ATC request | Dock request | Target hail | Radar ping |

## Combat

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Hull | Shields | Guns mode | Gimbals | Stagger fire |
| PIP precision | PIP grouping | Lead / lag | PIP fade | Weapon UI |
| Weapons power | Shields power | Remote turret 1 | Remote turret 2 | Remote turret 3 |

## Turret

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Hull | Shields | Weapons power | Shields power | Turret NVG |
| Gimbals | Stagger fire | PIP precision | PIP grouping | Lead / lag |
| PIP fade | Weapon UI | Light amp | Radar ping | Target hail |

## Ship systems

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Ship power | Engines | Shields power | Weapons power | Coolers |
| Sensors | Life support | Gravity gen | Shield emitters | Ship lights |
| Doors | Door locks | Port locks | Transformation | Ship model |

## Scanning

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Scan mode | Trigger scan | Scan focus + | Scan focus - | Radar ping |
| Speed | Heading | Altitude | Hull | Shields |
| Target hail | Starmap | Flight mode | Guns mode | Mining mode |

## Mining

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Mining mode | Laser type | Permanent mod | Consumable 1 | Consumable 2 |
| Consumable 3 | Scan mode | Scan focus + | Scan focus - | Trigger scan |
| Radar ping | Can mine | Hydrogen | Hull | Flight mode |

## Salvage

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Salvage mode | All heads | Left head | Right head | Fracture |
| Disintegrate | Focus modifier | Left modifier | Right modifier | Structure mod |
| Spacing + | Spacing - | Beam axis | Gimbal mode | Reset gimbal |

## Cargo and support

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Loading area | Tractor extend | Tractor retract | Refuel mode | Can tractor |
| Open doors | Close doors | Lock doors | Unlock doors | Lock ports |
| Unlock ports | Lights on | Lights off | Can refuel | Target hail |

## Ground vehicle

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Speed | Heading | Hull | Shields | Hydrogen |
| Flight ready | Ship power | Engines | Ship lights | Doors |
| Door locks | Starmap | Radar ping | Scan mode | Guns mode |

## Personal

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Health | Oxygen | Hydration | Nutrition | Pulse |
| Body temp | Breathable air | Pressure | Radiation | Locomotion |
| Inventory | Flashlight | mobiGlas | Helmet | Visor wipe |

## EVA

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Health | Oxygen | Hydration | Body temp | Pulse |
| Breathable air | Pressure | Gravity | Radiation | Outside temp |
| Inventory | Flashlight | mobiGlas | Helmet | Visor wipe |

## Contracts

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| Contract | Objective | Contract giver | Completed | Objectives |
| Jurisdiction | Armistice | CrimeStat | aUEC | Contracts |
| Starmap | mobiGlas | Greet | Salute | Wave |

## Diagnostics

| Col 1 | Col 2 | Col 3 | Col 4 | Col 5 |
|---|---|---|---|---|
| FPS | Server FPS | Ping | Packet loss | Shard |
| CPU load | GPU load | RAM | VRAM | Frame time |
| Cool warning | Power warning | Missile warn | Shield warning | Thruster warn |

## Dials (Live S — 2 dials)

| Page | Dial | Right | Left | Press |
|---|---|---|---|---|
| Flight dials | Speed limiter | IFCS speed limiter up | IFCS speed limiter down | IFCS speed limiter toggle |
| Flight dials | Operator mode | Operator mode cycle forward | Operator mode cycle back | Toggle Auto Follow / Manual |
| Scanning dials | Scan focus | Inc scan focus level | Dec scan focus level | Scanning trigger scan |
| Scanning dials | Operator mode | Operator mode cycle forward | Operator mode cycle back | Toggle Auto Follow / Manual |
| Industry dials | Tractor range | Tractor beam vehicle increase distance | Tractor beam vehicle decrease distance | Set salvage mode |
| Industry dials | Beam spacing | Salvage increase beam spacing | Salvage decrease beam spacing | Toggle Auto Follow / Manual |
| Power dials | Engine power | Power set thrusters on | Power set thrusters off | Power toggle thrusters |
| Power dials | Shield power | Power set shields on | Power set shields off | Toggle Auto Follow / Manual |

## Dials (CT / Live / Razer Stream Controller — 6 dials)

| Page | Dial | Right | Left | Press |
|---|---|---|---|---|
| Main dials | Speed limiter | IFCS speed limiter up | IFCS speed limiter down | IFCS speed limiter toggle |
| Main dials | Operator mode | Operator mode cycle forward | Operator mode cycle back | Toggle Auto Follow / Manual |
| Main dials | Scan focus | Inc scan focus level | Dec scan focus level | Scanning trigger scan |
| Main dials | Tractor range | Tractor beam vehicle increase distance | Tractor beam vehicle decrease distance | Set salvage mode |
| Main dials | Engine power | Power set thrusters on | Power set thrusters off | Power toggle thrusters |
| Main dials | Shield power | Power set shields on | Power set shields off | Power toggle shields |
| Industry dials | Beam spacing | Salvage increase beam spacing | Salvage decrease beam spacing | Salvage toggle beam spacing axis |
| Industry dials | Operator mode | Operator mode cycle forward | Operator mode cycle back | Toggle Auto Follow / Manual |
| Industry dials | Scan focus | Inc scan focus level | Dec scan focus level | Scanning trigger scan |
| Industry dials | Tractor range | Tractor beam vehicle increase distance | Tractor beam vehicle decrease distance | Set salvage mode |
| Industry dials | Speed limiter | IFCS speed limiter up | IFCS speed limiter down | IFCS speed limiter toggle |
| Industry dials | Shield power | Power set shields on | Power set shields off | Power toggle shields |
