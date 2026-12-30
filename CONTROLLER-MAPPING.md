# Shared Ryubing controller setup

Use one distinct virtual DS4/SDL controller for each of Players 1–8. Set each to **Joy-Con Left**, docked mode, with the unrotated left analog stick. Do not duplicate device IDs. Keep this same profile for both 8PM mods.

| QR Controller output (PS4) | Ryubing Joy-Con Left assignment | Game action |
| --- | --- | --- |
| Cross (A) | D-pad Down | A |
| Circle (B) | D-pad Left | B |
| Square (X) | D-pad Up | Y |
| Triangle (Y) | D-pad Right | X |
| L1 | SL | Left shoulder |
| R1 | SR | Right shoulder |
| Select / Back | Minus | Menu |
| Left analog stick | Left stick | Move / aim |

For the existing shared profile, the unused right-side fields were A = host B, B = host A, X = host Y, Y = host X, Plus = Start. Do not change these if already using the working profile. No extra axis rotation, inversion, or motion input is required.

Start QR Controller before Ryubing, check all 8 distinct inputs in the emulator's input settings, and load the game-specific HTML via QR Controller's custom layout workflow. This HTML uses QR Controller's own bundled CSS and JavaScript; it is not a standalone web application. Back up your emulator config before editing. No machine-specific configuration or IDs are distributed.
