# Hunt 22: the search app
A small Windows app (Python and Tkinter, with a fast C++ engine) that looks for a red/blue colouring of the lines between 22 points in which no two points
share 8 red or 5 blue neighbours. It ran on a home PC (i5-6500) for more than 10 hours. Its best result had **one** broken pair: [`../near-miss-1.txt`](../near-miss-1.txt).

![The best colouring it found](../img/near-miss.png)

**It could never have reached zero.** According to the computer proof in [`../NOTES.md`](../NOTES.md) (waiting for outside review), no such colouring exists.
A search like this can find an answer, but it can never prove that there is none. It is kept here as part of the story, and because it is a clear example of
simulated annealing with a live view.

## Run it
You need Windows, Python 3.8 or newer and a processor with AVX2. Download the folder and double-click `Quick test (21 points).bat`. That case has a solution, and
the app usually finds one within a minute. `Start Hunt 22.bat` starts the 22-point search. More detail is in `README.txt`.

| File | What it is |
|---|---|
| `hunt22.pyw` | the window: start, pause, saved progress, picture of the best colouring |
| `engine.cpp` | the search engine, version 2 (`engine-v1.cpp` is the first version) |
| `engine.exe` | `engine.cpp` compiled with MinGW-w64. It is not signed, so Windows may warn you; the build command is at the top of `engine.cpp` |
| `checker.py` | checks a finished colouring with separate code |

Written by Claude, Anthropic's AI model, for Padmashree Jha, who ran it.
