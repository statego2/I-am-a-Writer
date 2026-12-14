# I am a Writer — Local Studio

## One-time Mac installation

If the old development server is running, stop it with Ctrl+C in its Terminal. In your existing checkout:

```bash
git pull --ff-only
bash install-mac.sh
```

Open **I am a Writer** in ~/Applications (Spotlight/Finder). The launcher starts a loopback-only Python backend and opens http://localhost:8000. Use the same browser and hostname as before; the first launch migrates the existing v3 browser project to disk if the disk is empty. Export a safety copy from the old UI before installation if possible. No private project is committed.

## Daily use

- ↻ Update: flush current edits, fetch the fixed public GitHub repository's main branch, stage compatible frontend assets and switch the active release. Reload automatically. Roll back via ··· if needed.
- The backend and launcher themselves are not hot-updated; their upgrades require rerunning the installer and restarting the server.
- Project changes are debounced and committed to SQLite. "Στον δίσκο ✓" means the latest save was acknowledged. A browser recovery mirror is retained, and concurrent stale revisions are rejected.
- The same project opens on each launch. Import is only needed to replace it explicitly.
- ··· → Ιστορικό restores a previous revision (the current revision remains in history). Backup creates an independent JSON copy. Automatic JSON snapshots occur on the first successful save of each hour with activity.
- Data resides in ~/Library/Application Support/I am a Writer/Data, separately from Code and Releases. Back up that folder to an independent disk. Revision history currently grows without automatic pruning.
- The application uses a browser window, not a fully native editor. Local Ollama is optional.

## Tests

`python3 -m unittest -v test_server` runs storage and failed-update regression tests. GitHub CI runs them on pushes. Browser and macOS launcher acceptance tests still require a real Mac. The update mechanism validates compatibility markers but cannot guarantee every future release is visually or behaviorally correct; rollback is provided.

The original v0.2 is available at /legacy.html. The v3 project migrates only from the same browser origin; other browsers, hostname or port require a one-time export/import. No story data is bundled.
