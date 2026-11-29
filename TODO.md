# Follow-up work and limitations

The September 2026 review fixes are covered by local regression tests. They do
not replace installation acceptance or guarantee delivery by third-party devices.

- Validate install, reload, unload, dashboard rendering, options updates, and selected
  transport failures on a supported Home Assistant instance before a release.
- Validate discovery across differing HA registry/device layouts and ambiguous ownership.
- Evaluate durable queue storage and retries if restart-safe delivery is required.
- Extend dashboard accessibility and live-HA acceptance coverage. Synthetic Chromium
  desktop/mobile checks cover rule editing and channel controls; unit tests cover
  registrations, templates and service contracts without contacting real devices.
- The registry discovers supported static YAML calls and selected-event patterns;
  arbitrary Jinja programs cannot be exhaustively enumerated and require runtime events.
- Correlation/learning engines, a webhook API, clustered delivery, and a scheduled
  daily digest are not implemented features of this repository.
