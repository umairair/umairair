# Umair Malik

Software developer in Toronto and Ottawa, currently a Data Development Intern at Public Services and Procurement Canada. Outside work I build an AI that plays Minecraft, an audio editor that runs entirely in the browser, and a trivia game you play with your eyes.

[LinkedIn](https://linkedin.com/in/umairmal)

## Projects

### [GMI](https://github.com/umairair/gmi): an autonomous Minecraft player

A Claude model decides what to do and talks to players, while a TypeScript controller on Mineflayer carries out each decision at 20 ticks a second with reflexes that never wait on the model. Movement, chat and autonomous play are each measured with reproducible harnesses.

- **163/165 trials across 33 movement scenarios**, and 100/100 against stock Mineflayer Pathfinder's 28/40 on the 20 scenarios they share.
- 95.5% intent accuracy on a held-out set of chat requests; an iron pickaxe from an empty inventory in 3/3 runs.
- Built with coding agents (Claude Code and Codex) under an unattended, supervised runner. I set direction and judge the gameplay; the agents implement, test and review each other.

[Benchmarks](https://github.com/umairair/gmi/blob/main/docs/benchmarks/movement.md) · [Status and known limits](https://github.com/umairair/gmi/blob/main/docs/STATUS.md)

### [sloverb](https://github.com/umairair/sloverb): slowed + reverb in the browser

Open a song, change its speed and reverb, save an MP3. First launched in February 2025, when it passed 10,000 uses, and rewritten in November 2026.

- Playback and export share one Web Audio graph. The reverb is generated in code, and MP3 encoding runs as WebAssembly in a Web Worker, so local files are never uploaded.
- YouTube imports go through a FastAPI relay and a home worker that authenticates with Ed25519-signed requests, with replay protection and per-job time and size limits.
- Vitest and pytest suites, CI on Linux and Windows, a speed check that fails the build on slow transitions or costly animations, and a Lighthouse 100 across the board.

[sloverb.app](https://sloverb.app) · [Design decisions](https://github.com/umairair/sloverb/blob/main/docs/decisions.md)

### [EyeDecide](https://github.com/umairair/eyedecide): a game played with your eyes

A higher-or-lower trivia game you answer by looking at one of two cards, using an ordinary webcam and no server.

- **3rd place for Best Overall Project and the Wolfram Award at cuHacking 6 (2025)**, built solo in 36 hours.
- The rebuild fuses head and eye signals, calibrates each player with a Fisher discriminant, and keeps retraining during play behind regression checks. In a simulated-player test suite with injected sensor faults, it made 968 picks with none wrong.
- The question decks are built offline from public sources such as Wikidata, the World Bank and SteamCharts.

[Play it](https://eyedecide.vercel.app) · [Devpost](https://devpost.com/software/eyedecide-4dwxhn) · [Original hackathon code](https://github.com/umairair/cuhacking2025)

## Smaller projects

- [react-facemesh-starter](https://github.com/umairair/react-facemesh-starter): the React + TensorFlow.js webcam starter EyeDecide began from.
- [uoschool](https://github.com/umairair/uoschool): an unfinished uOttawa course scheduler (Django, PostgreSQL, React) that scrapes live sections from the public class search. [alluocourses](https://github.com/umairair/alluocourses) collects the full course catalogue.
- [huffmanator](https://github.com/umairair/huffmanator): a Huffman file compressor in Java, written for a data structures course.

## Where to look for what

| Area | Where it shows up |
| --- | --- |
| AI agents and evaluation | GMI: model-driven planning, tool use, benchmark harnesses, model comparisons |
| Computer vision and HCI | EyeDecide: MediaPipe face landmarks, sensor fusion, calibration, gaze input |
| Audio and real-time | sloverb's Web Audio DSP and workers; GMI's 20 Hz controller |
| Backend and security | sloverb's job API, signed worker protocol and process containment |
| Testing and CI | Simulation-based tests in EyeDecide, benchmark suites in GMI, CI in sloverb and EyeDecide |
| Data | EyeDecide's offline data snapshots; course scrapers for uOttawa |

Languages: TypeScript, JavaScript, Python, Java.
