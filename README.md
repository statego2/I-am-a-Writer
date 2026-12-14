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
