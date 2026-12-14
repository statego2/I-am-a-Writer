# I am a Writer

A local-first experimental narrative design studio. Edit the story rather than just its prose.

## Run

Clone or download this repository and open `index.html` in a modern browser. No build step or dependencies. For a stable local origin, run `python3 -m http.server 8000` in the repository directory and open http://localhost:8000.

## v0.1

- Vision, scene board with drag-and-drop, presentation-order timeline, story bible and manuscript.
- Scene direction, duplication, reordering and undo (session only).
- Context-aware AI brief generation, manual copy/paste response, alternatives and explicit prose replacement.
- Browser-local autosave and JSON backup/restore; Markdown manuscript export.

No direct LLM integration yet. Browser storage is not encrypted or synced, and can be cleared; export backups. Review the AI brief before sharing with an external model. No original novel content is included in this public repository.

## Next experiments

1. Import the original novel and creative bible privately, preserving source and canon status.
2. Compare montage, graph and hierarchical editing workflows.
3. Add structured AI proposals, diff and approval, scoped context and continuity checks.
4. Add durable revision history and separate story chronology from presentation order.

This is an initial implementation, not a production-ready editor. Browser interaction testing remains to be done.

## v0.2 — director's workspace

- Overview: creative session starters and unfinished scenes.
- Montage: drag scenes across act/thread lanes; filter by title, POV, purpose or beat.
- Timeline: separate sortable story-time keys from presentation order.
- Director fields: scene purpose, emotion, thread, time and linked canon; split and merge scenes.
- Relationships: explicit causal/thematic links between scenes and canon entries.
- Source Inbox: import original Markdown/TXT/JSON as reference, not canon.
- Revisions: named persistent browser-local checkpoints (up to 20; not included in project JSON).
- Optional Ollama connection: start your local server, install a model and allow the precise browser origin (e.g. `http://localhost:8000`) through Ollama's OLLAMA_ORIGINS configuration if required. The app sends only the visible brief to 127.0.0.1:11434 after confirmation. No external API or credentials required. Use manual AI bridge as fallback.

For this version use `python3 -m http.server 8000 --bind 127.0.0.1` from the project directory and open http://localhost:8000. Existing data in the same browser origin is retained; export JSON from the old origin before switching.

Do not commit private story sources or exports to this public repository. Keep them outside the checkout. The full novel has not been recovered or included.
