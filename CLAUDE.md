# Lesefuchs (hackathon repo)

A child reads aloud to a felt fox, fully offline. Start with `GETTING-STARTED.md` and `DESIGN.md`, then `docs/architecture.md` (how the loop works), `docs/team-brief.md` and `docs/motion-spec.md`.

## Rules (non-negotiable)
- **No children's data:** never add recordings, names or transcripts of real children. `.gitignore` blocks audio except `assets/ui/sounds/`.
- **Offline only:** no cloud APIs, CDNs or web fonts. Models via Lemonade at `http://localhost:13305/api/v1`.
- **Design:** use `assets/ui/tokens.css` variables, never raw hex. Gold (`--gold`) is the only marking color for the child. No red, no scores, no „falsch“.
- **Copy:** everything the fox says comes from `assets/content/phrases.json`. Never show free model text to the child.
- **Feedback:** no live right/wrong marks while a page is read; live feedback only in Silbenzauber (single-word practice). Details: `GETTING-STARTED.md` §6.
- **Motion:** the text never moves; characters move beside it; one animation at a time; respect `prefers-reduced-motion`. Spec: `docs/motion-spec.md`.
- **Sound:** nothing plays while the mic records or TTS speaks.
- **Hackathon rules:** main features are built on the day in `src/` and `server/`. Never import or copy code from `prep/` or `docs/reference/`; they are reference only. Every prepared file is listed in `HACKATHON.md`; add what you build under "Built during the hackathon".
- Stack: Vite + React + TypeScript frontend, FastAPI backend, Whisper-Large-v3-Turbo + Qwen3-VL-4B on Lemonade, Piper TTS.
