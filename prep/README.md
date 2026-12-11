# prep/: made before the event, reference only

The hackathon rules allow boilerplate, templates and libraries in advance, but **the main features must be built during the five hours**. So nothing in `prep/` or `docs/reference/` is imported by the app or copied into `src/` or `server/`.

| Folder | What | How we use it on the day |
|---|---|---|
| `prep/reading-bench/` | Scripts that tested Whisper on test readings before the event (alignment, variant scoring, error counts) | Read them for the numbers and the pitfalls. The app's own reading check is written on the day |
| `prep/prompts/` | Prompt drafts from model benchmarks | Starting text for the orchestrator prompt, rewritten for the app on the day and listed in `HACKATHON.md` |
| `docs/reference/` | Scene previews (multiplane, video version) | Visual target: positions, depths, timings. The scene component is built on the day |

Everything here is listed in `HACKATHON.md` under "Prepared before the event".
