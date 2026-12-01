# FOCUS

A Windows desktop app that turns a goal into a short plan and nudges you when you drift to an app that has nothing to do with the step you are on. The plan comes from a local LLM, so nothing leaves your machine.

![FOCUS: the setup screen, the step overlay and a drift nudge](docs/screens.png)

*The three windows, rendered from the app's own code with a hand-written example plan (see `docs/render_screens.py`).*

## The problem

Planning and doing pull in different directions. You decide what to do, start, and ten minutes later you are in a browser tab that feels like work but is not the work. Most focus tools either block sites by fixed rules or report afterwards how the time was spent. Neither knows what you are trying to do right now.

## How it works

1. **Plan.** You type a goal, for example "Write the first draft of my project report". `planner.py` sends it to a local model (`llama3.2` through Ollama) and asks for 4 to 6 steps. For each step the model also lists the apps you would plausibly use, as keywords such as `winword`, `docs.google` or `vscode`.
2. **Show.** A small always-on-top overlay (`overlay.py`) shows the goal, the steps and the current one. You click "Mark Step Done" to move on.
3. **Watch.** A background thread (`monitor.py`) reads the title and process name of the foreground window every 3 seconds, using `win32gui` and `psutil`. It reads window titles only, not screen content.
4. **Nudge.** If two checks in a row (about 6 seconds) find an app that matches none of the current step's keywords, a nudge (`nudge.py`) shows what you should be doing and where you are. It shows at most one nudge every 30 seconds. You can snooze it for 5 minutes, and it closes by itself when you switch back to a matching app.

The parts talk through Qt signals; `main.py` creates them and wires them together.

## Result

FOCUS works end to end on Windows: goal in, plan out, overlay on screen, nudges on drift. It has not been measured with users, so there are no numbers on time saved.

Known limits:

- Matching is by keyword, so a browser tab counts as on task if its title contains an allowed keyword, whatever the page is.
- The plan's app list is only as good as the model's guess. A wrong guess means false nudges for that step.
- Windows only, because of `pywin32`.

## Run it

1. Install [Ollama](https://ollama.com/) and pull the model: `ollama pull llama3.2`
2. `pip install -r requirements.txt` (Python 3.9 or later)
3. With Ollama running: `python main.py`

To change the model, edit `MODEL` in `planner.py`. The polling interval is set in `main.py` (`WindowMonitor(interval=3)`).

## Stack

Python, PyQt5, pywin32, psutil, Ollama (`llama3.2`).

## License

MIT, see [LICENSE](LICENSE).
