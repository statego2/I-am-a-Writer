# I am a Writer — Studio v3

An experimental, local-first creative workspace for developing stories without being forced to write prose.

## Open

```bash
git pull
python3 -m http.server 8000 --bind 127.0.0.1
```

Open http://localhost:8000. No dependencies or build step.

## Three interaction prototypes

- **Σκηνές** — edit story moments, reorder with drag-and-drop or arrows, optionally expand into prose.
- **Συζήτηση** — creative conversation with an optional local Ollama model or a manual copy/paste AI bridge. Structured proposals for a new scene, scene edit or vision edit are previewed and need explicit approval.
- **Δομή** — move between the overall story idea, optional chapters and scenes.

All three share the same local project. The world dialog contains only explicitly confirmed material. The new project begins empty; there is no invented plot or automatic import from v0.2.

## Local AI

In Συζήτηση → Ρυθμίσεις AI, enter the name of an installed Ollama model. Ollama must be running on 127.0.0.1:11434; configure its allowed browser origin (http://localhost:8000) if required. Sending a message explicitly sends the project context and recent conversation to the local model. No cloud integration, no API key. The manual bridge is available without Ollama; review context before sharing with any outside service.

## Privacy and backups

This public repository contains application code only, not the novel. Keep private project files outside the checkout. Use ··· → Εισαγωγή έργου to load a v3 JSON project; export backups regularly. Local storage can be cleared, and is not encrypted. Undo is session-local. The old v0.2 application and its old local storage are accessible at http://localhost:8000/legacy.html on the same origin; old content is not automatically migrated.

## Validation

JavaScript syntax checked; 13 smoke checks passed in a simulated DOM, including view rendering, scene creation/reorder, local save, explicit approval and rejection of stale or invalid proposals. Real-browser interaction, visual polish and live Ollama integration still require testing. This is a prototype, not a finished production editor.
