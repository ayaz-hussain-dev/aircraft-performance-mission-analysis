# Configuration format

Each JSON configuration contains four sections:

- `aircraft`: aerodynamic geometry, drag polar, lift limits and thrust
- `masses`: OEW, payload, fuel and limit masses
- `mission`: cruise condition, TSFC, fixed/fractional burns and reserve
- `mass_items` / `cg_envelope`: loading stations and piecewise-linear limits

The code does not hard-code a particular aircraft. A new configuration can be
created by copying either example and changing the values.
