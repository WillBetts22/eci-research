# Nightly ECI Research

An automated research cycle. Every night a cloud Claude agent picks **one** question from `QUEUE.md`, draws a random N from 2–5, splits the work into N self-contained parts, and opens N PRs titled `Nightly research YYYY-MM-DD — <QID> (part K/N): …`, each with its own executed notebook. Will reviews it in the morning and merges.

| File / folder | What it is | Who edits |
|---|---|---|
| `PROTOCOL.md` | The exact procedure the agent follows | Will |
| `QUEUE.md` | Prioritized questions. Reorder it to steer the agent | Will |
| `runs/<date>_<QID>-pK-<slug>/notebook.ipynb` | One executed write-up per part (N = 2–5 parts a night) | Agent (new files only) |
| `proposals/<date>.md` | New research avenues the agent found | Agent → Will promotes to `QUEUE.md` |
| `data-requests/<date>-<slug>.md` | Data problems found, external data needed | Agent → Will fulfills |
| `lib/eci.py` | Shared ECI helpers (created by Q01) | Agent, when a question calls for it |

**Morning review:** read the PR's TL;DR and the "⚠️ Needs your input" section, skim the notebook, then merge. PRs don't conflict with each other, so merge them in any order. If a night's question needs external data, add the file and note where you put it in `QUEUE.md`.

The routine is managed at https://claude.ai/code/routines. Pause or delete it there.
