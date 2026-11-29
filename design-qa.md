# Herald dashboard design QA

Final result: passed

## Reference and capture

Selected option 1: `exec-276e52b2-ea78-4a7f-8a31-693fceb33f39.png` (1360 × 1157 raster).
Implementation: `preview-desktop-native.png` (1820 × 1546).
Combined comparison: `comparison.png` (2720 × 1157, source left, normalized implementation right).

The final desktop DOM viewport was 1011 × 859 CSS pixels; the in-app browser reported page zoom 0.90 and retina device scaling. CDP native capture was used because the regular screenshot API clipped/scaled this view inconsistently. The implementation image was resampled to the source raster dimensions, preserving aspect ratio within rounding. Source CSS density is unknown: this is a normalized composition comparison, not a claim of pixel-identical CSS geometry. Preview uses explicitly synthetic events/counters and a Material switch adapter; production uses native HA icons and switches.

## Comparison and repairs

- P2: original overview minimum height pushed footer beyond viewport. Replaced fixed minimum with remaining-height layout; footer stays visible.
- P2: event panel and quick modes clipped primary content on a compact desktop. Added density adjustments for that viewport; four event descriptions and all three quick controls are visible. The event container remains independently scrollable for longer titles/history.
- P2: status circle inherited the large metric-icon size. Added a more specific 20px rule.
- P2: banner lettering was absent from the initial hero asset. Generated an edited raster asset with the selected banner content.
- P2: native select showed its first option on initial rendering instead of actual state. Bound selection to each option.
- P2: invalid number edit showed an earlier success message. Error now replaces stale success feedback.
- P3 accepted: native MDI shapes differ slightly from the generated mockup. CTA wrapping and compact event type size respond to available viewport width. The hero illustration follows the selected owl/library concept but is not an exact pixel copy.

Roboto, dark teal surfaces, cyan actions, purple AI, amber warnings/maintenance and peach timers match the visual direction. Metric assets and hero are packaged WebP files. No modal line animation, scene tiles or fabricated time series were added. All six tabs preserve existing Herald capabilities.

## Interaction and responsive evidence

All six tabs opened. Event details open with native dialog and Escape restores focus. Exact rule opens its editor; unsaved preview does not send notification. Switch edits wait for reported HA state. Numeric edits use native keyboard change, range rejection resets the display and does not issue a service. Nested editor tests verify drafts survive normal state updates. Tab End moves selection to Diagnostics.

Empty state disables event actions and displays explanatory copy. Offline state uses unknown counters and disables switches/rule actions. Narrow viewport (506 CSS px) stacks cards and scrolls only the tab strip horizontally; document and dashboard widths match. Tablet viewport (853 CSS px) keeps content within document width. Temporary viewport overrides were reset. Preview console errors/warnings: none.

No P0/P1/P2 findings remain in this reviewed scope. Transport delivery on physical devices was not exercised by this dashboard QA.

## Final live acceptance — 0.5.1

Final result: passed. Reviewed the installed dashboard in Home Assistant 2026.9.4 after HACS update and successful `ha core check` / `ha core restart`. HACS visibly reports v0.5.1. All 54 installed package files match the published source; downloaded ZIP SHA-256 matches GitHub release digest (8b86ba15b3df09105870fb4f0d20b451a36da388e6f21a083430d5a1e849eaa8).

- P2 fixed: hiding the surrounding HA header left an extra 56px at the bottom. Optional `fullscreen: true` now sets the card header offset to zero. The local Herald dashboard uses this option and its own kiosk setting. At 1357 × 1154 CSS px, the dashboard starts at (0, 0), height is 1153.846px, document width is 1357px; no horizontal overflow.
- Fresh live capture after this repair: `live-analytics-final.png` (1357 × 1154). Visually reviewed full-page composition and visible footer. HACS proof: `hacs-installed-0.5.1.png` in the same artifact directory.
- All six tabs were inspected live in 0.5.0; Overview and Analytics were rechecked in 0.5.1. Persisted live counters remain 3 events / 8 sends / 0 queue / 0 errors / 3 AI requests after restart. These counters describe service handoff, not receipt on physical devices.
- Read-only live configuration check completed earlier without sending notifications. Native quick controls are bound to actual Herald entities. Physical-device delivery was not exercised.
- No Herald warning/error messages in the captured browser console. Existing unrelated custom-sidebar and other plugin warnings are outside this patch.
- Validation passed: 504 Python tests, 46 frontend tests, 13 real HA API tests; Ruff, syntax, bundle/gzip parity, strict documentation build, metadata and release/package checks. Final main build/validate/pages and tagged release succeeded. The separate release-please workflow cannot create PRs under existing repository Actions settings; manual tagged release was used without changing those settings.

No P0/P1/P2 findings remain in the dashboard scope.
