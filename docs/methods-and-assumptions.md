# Methods and assumptions

## Atmosphere

The atmosphere module implements the International Standard Atmosphere from
-500 m to 20 km. It includes the tropospheric lapse-rate layer and the lower
isothermal stratosphere. Dynamic viscosity uses Sutherland's law.

## Drag model

The aircraft uses a parabolic drag polar:

```text
CD = CD0 + k CL²
k = 1 / (π AR e)
```

This supports preliminary performance calculations and makes the effect of
aspect ratio, zero-lift drag and Oswald efficiency explicit.

## Stall speed

```text
Vs = sqrt(2 W n / (rho S CLmax))
```

The load-factor input also allows accelerated-stall estimates.

## Climb

Rate of climb is calculated from excess power:

```text
ROC = (Tavailable - D) V / W
```

A density-ratio thrust-lapse approximation is used. This is appropriate for a
portfolio-level preliminary model, but not engine-deck replacement.

## Range and reserve

Cruise fuel is calculated using the jet Breguet range equation. Reserve loiter
uses the endurance form. TSFC is supplied through the aircraft configuration,
so alternative propulsion assumptions can be compared without changing code.

## Runway estimates

Take-off and landing calculations are preliminary ground-roll estimates based
on representative speed and average acceleration/deceleration. They are useful
for comparing configurations, not for certification or operational planning.

## Hydrogen concept configuration

The included hydrogen narrow-body example uses a configurable preliminary
concept definition. Aerodynamic and propulsion parameters are treated as
engineering assumptions in the JSON configuration and can be replaced without
changing the analysis code.
