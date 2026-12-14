# Changelog

## 0.0.13.5 — 2026-12-14

- Add the entity label `digitalstrom_zone_fallback` to opt a non-dimmable light into room control during a native absence. Use only where light group 1 scenes 5 and 0 switch the lamp on and off. The integration checks that it is the only light output before each room command.
- While absent, the existing light shows the estimated dSS scene state. Direct output control and reporting resume when the device returns. Other entities retain their native availability.

## 0.0.13.4 — 2026-10-23

- Share one dSS cached-output snapshot across individual lights, blinds and switches for up to five seconds, replacing repeated per-channel HTTP reads. Position, tilt, colour controls and entity identifiers are preserved.
- Batch consumption-only circuit power/energy reads across meters, keeping missing readings unknown and preserving producer-meter semantics.
- Invalidate output snapshots after commands, including failed commands; serialize overlapping reads/writes and briefly share read failures to avoid retry bursts.
- These changes reduce dSS HTTP requests. Device sensor readings already use events and output polling already reads the server cache; no reduction in measured physical bus traffic is claimed. Firmware checks remain every six hours.

## 0.0.13.3 — 2026-10-13

- Skip duplicate server discovery before making a network probe. Abort disconnected new-server discovery cleanly instead of raising an unhandled job exception.
- Includes all compatibility and polling improvements from 0.0.13.2.

## 0.0.13.2 — 2026-10-13

- Use platform-correct entity IDs while retaining existing unique IDs and registered entities.
- Resolve parent devices through registry IDs instead of deprecated identifier links.
- Keep digitalSTROM button groups separate from Home Assistant's entity group property.
- Use the supported parts-per-million unit for CO/CO2 sensors.
- Skip redundant climate polling when no supported PID climate zones are configured; preserve retryable configured climate entities on an initial connection failure.
- Check circuit firmware every six hours instead of every fifteen minutes. Manual refresh and installation remain available; light, blind, sensor and availability polling are unchanged.

## 0.0.13.1 — 2026-10-07

- Recover device availability after dSS rediscovery even if the ready event was missed; reconcile authoritative presence once per minute.
- Preserve unavailable status for devices that dSS still reports absent.
- Fix parent availability propagation and the scene entity domain.
- Read consumption-only meters through the metering endpoint to avoid querying disabled production archives; retain the existing path when production metering is enabled. Missing readings remain unknown.
- Preserve the v0.0.13 configuration and entity identifiers.

Validation: nine isolated availability and six metering regression cases, deployed HA import/config checks and live presence comparison. This release does not repair electrical communication problems.
