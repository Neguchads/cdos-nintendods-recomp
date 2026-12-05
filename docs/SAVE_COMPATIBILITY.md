# Save Compatibility Guardian — candidate v1.0

Status: draft integration candidate, tested offline with synthetic data on Linux; no runtime or release approval. Prepared against development `835b47691271e4245f7cc8284913066aeb25a475` on 2026-12-05. Track #72 (save interoperability/QA) and #73 (distribution and rollback). No game feature expansion.

## Historical contract

Eight inspected release manifests (v1.0.0, v1.0.1, v1.1.0, v1.2.0, v1.3.0, v1.3.1, v1.4.0, v1.4.1) all declare `{data}/saves/dos.sav`, `{data}/saves/dos-settings.ini`, `{data}/run/savestates` and `{data}/run/firmware_state.bin` as the corresponding runner arguments. Starting with the inspected v1.3.0, the save retention list also includes definitive and profile directories; v1.4.0 adds cheats JSON. The current `game.toml` specifies EEPROM, 8192 bytes. Path continuity is documentary evidence, not proof that historical saves load correctly.

The standalone Windows launcher and play.bat resolve saves relative to their installation root (`saves/dos.sav`, `run/savestates`). A new extraction directory may therefore look like a fresh game even if old files still exist. RecompLauncher uses its managed data root. Preserve the original root and never assume one is the other. Profile IDs and mod-stack identities must remain isolated; do not automatically copy a modified save to the original game or to a different profile.

## Implementation and adoption

1. Honor AGENTS.md and Automata v1.2 live lease, reservation, exact-head review, CI and human QA gates. Use a focused topic branch targeting development. No main/release/permission mutations or bypass of the protocol.
2. This candidate includes the offline guard, tests, receipt example and RBS publisher change. Review the exact diff; the publisher change was prepared from audited blob `1f912a79c30ef29fc26b8c95187e8d1dc51369be`. English roadmap, handoff, RBS documentation and quality gates are updated without replacing historical content.
3. Run `python -m unittest discover -s tests -v` and `python tools/save_release_guard.py check-manifest recomplauncher.json --game-config game.toml`. Existing Python CI (Windows/Linux) discovers the added tests automatically. RBS release test discovery also runs them. No new workflow is necessary. Require exact-head CI and reviewed native tests. Do not treat this offline Python suite as game validation.
4. Before opening a release draft through RBS, complete the actual game/launcher QA matrix below. Fill a local copy of `quality/save_compatibility_receipt.example.json` with genuine evidence. Invoke the existing publisher with `--save-qa <reviewed-receipt.json>` along with its existing required arguments. The candidate patch fails closed if the receipt is absent, incomplete, stale, for a different commit/archive, or not for the current latest stable release. No release can be approved from synthetic receipt examples. The receipt validates structure and binds the artifact; it cannot authenticate reviewer claims. Manual GitHub releases can bypass this script, so maintainers must adopt the gate for every publication path. Administrative protection is not changed.

## Local backup and migration utility

Close the game and launcher first. Do not run while another process can write saves. Use separate existing directories for source, destination and backup parent. The tool is for maintainers/advanced users with Python 3.11+; the candidate does not ship a new runtime automatic backup or change how existing launchers resolve paths.

```
python tools/save_release_guard.py backup OLD_DATA BACKUP_DIRECTORY --confirm-game-closed
python tools/save_release_guard.py migrate OLD_DATA NEW_DATA BACKUP_DIRECTORY --confirm-game-closed
python tools/save_release_guard.py migrate OLD_DATA NEW_DATA BACKUP_DIRECTORY --relative saves/profiles/EXACT_PROFILE/dos.sav --confirm-game-closed
```

The backup retains all regular files under `saves` and `run/savestates` and writes a `COMPLETE.json` checksum manifest last. A partial snapshot is not a completed backup. Migration copies a single exact 8192-byte raw save, with no conversion or overwrite, into the same relative profile path after verified backup; identical destinations are a no-op. Differing destinations, invalid sizes, linked directories, unsupported filesystems or backup errors stop the operation. Publication uses an atomic no-replace hard link, supported on typical NTFS and Linux filesystems; unsupported filesystems fail closed. Do not use the utility in hostile/concurrently modified directories. Keep backups private and offline; no game or save data is transmitted. For `.dsv`, use the existing reviewed `tools/save_interop.py` or F1 import with separate backup and validation. Size alone cannot establish game-content validity. Never import savestates automatically; back them up as opaque data.

## Human acceptance matrix — required for each candidate artifact

Record candidate SHA, ZIP SHA-256, previous stable version, reviewer, date, environment, test procedure, observed result and evidence reference. Use local legally supplied USA ACVE game data and local test saves; no raw save/ROM contents in GitHub or reports. Test previous stable saves at early, middle and late progression (multiple slots, inventory, souls, map, bosses), plus the oldest supported direct upgrade path. Test normal save, quit, reload, save again; compare progression and original file backup. Test clean original and an authorized exact mod profile separately. Confirm bad/truncated/unsupported files are not overwritten or treated as an empty new game. Incompatible savestates must be rejected safely and preserved, with normal battery-save fallback. Confirm downgrade/rollback from the pre-update backup, not from data rewritten by a newer engine. Test both standalone update in the same folder and migration to a new folder; test the external RecompLauncher GUI update and rollback with data retention. No blanket compatibility claim until these are accepted.

## Runtime work still needed

Implement versioned save-format and profile-identity contracts, backup-before-first-write in the actual launcher/runtime for updates, safe error UX for unreadable saves, explicit handling of incompatible savestate schema versions, optional user-assisted discovery of old standalone folders and local recovery UI. Preserve existing 8192-byte raw payload without adding a header; use separate version metadata if needed. Never silently create a blank replacement when an existing save cannot be read. Test hard-link behavior or choose a platform-native atomic no-replace primitive before distributing the helper. Integrate automatic backups with the real updater only after Windows and launcher QA. Release draft gate is a separate protection layer, not a replacement for runtime safety.
