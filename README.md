# SciSnap — AI STEM Tutor

**Track:** Education · **STEM2Connect AI Hackathon 2026** · **Author:** Raihan Pratama (Politeknik Caltex Riau, Indonesia) · Solo entry

## The problem

Many students get stuck on the same STEM homework questions — Ohm's law, quadratic
equations, photosynthesis — and the help they find online either assumes too much,
needs a paid account, or needs a fast internet connection. Students without API
credits or reliable internet are left behind.

## The solution

SciSnap is a free, offline AI-style tutor that runs entirely in the browser — no
sign-up, no API key, no data leaving the device:

1. **Explain a concept** — ask in plain words ("how does ohm's law work?") and get a
   short summary, step-by-step method and a worked example. Five concepts ship with
   v1: Ohm's Law, Quadratic Equations, Photosynthesis, Motion, Atomic Structure.
2. **Solve a problem** — fill in what you know and SciSnap solves for the unknown:
   Ohm's law (V = I × R), quadratic equations (with discriminant), kinematics
   (v = u + at, plus distance), and a unit converter.
3. **Adaptive quiz** — 6 questions mixed easy / medium / hard across Physics,
   Mathematics, Biology and Chemistry, with hints and an explanation after every
   answer.
4. **Personalised study plan** — built from your quiz answers and hints used; it
   names your weak subjects and tells you exactly what to review next.

## How to run

### Web app (the demo)

```bash
cd web
python3 -m http.server 8000
# open http://localhost:8000 in any browser
```

Or just open `web/index.html` directly — there is no build step and no server
dependency. Progress is stored only in the browser's `localStorage`.

### Python engine (same logic, tested)

```bash
python3 src/stem_tutor.py          # quick demo
python3 -m unittest discover -s tests -v   # 26 tests
```

Requires Python 3.10+ and nothing else (standard library only).

## How the "AI" works

SciSnap's tutor is a transparent, rule-based AI: keyword matching picks the concept,
a decision tree picks the right formula, and the quiz adapts difficulty by level.
It is deliberately explainable — every answer shows its working — because a tutor
students cannot follow is not a tutor. No external AI API is used, so the app works
fully offline and costs nothing to run. That is a design choice, not a limitation:
the hackathon rules explicitly allow projects without an integrated AI feature when
API credits are unavailable, and SciSnap documents that here.

## AI tools used (disclosure, as required by the rules)

- **Muse (Meta's AI assistant)** was used as a coding assistant to draft and
  structure the code, tests and documentation. Every function was then run and
  verified by the author: all 26 unit tests pass, and the web app was exercised
  end-to-end (explain → solve → quiz → study plan).
- **Piper (local neural TTS, en_US-lessac-medium)** generated the narration voice for the demo video (`demo-video-narrated.mp4`).
  The voice is synthetic; no person's voice was recorded.
- No AI-generated images, no facecam, and no copyrighted material are used.

## What I learned

- How to turn textbook procedures into small, testable functions (one function per
  formula, one test per edge case — e.g. a zero discriminant, a zero resistance).
- That an adaptive quiz is mostly bookkeeping: track difficulty, hints and weak
  subjects, and the "personalisation" follows.
- That the most valuable feature is not the solver but the explanation after a
  wrong answer — that is where learning happens.

## What I would do next

- Add more concepts (trigonometry, chemical reactions, waves) and a spaced-
  repetition mode that re-asks missed questions the next day.
- Add an optional free-tier LLM explainer for questions outside the concept bank,
  keeping the offline mode as the default.
- Localise the interface into Bahasa Indonesia.

## Project status

Built entirely during the hackathon period (November 2026) for this submission.
There was no pre-existing project; all code, questions and content are original.
