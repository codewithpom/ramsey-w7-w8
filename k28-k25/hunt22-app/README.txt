HUNT 22, version 2
==================

New in version 2
  The search now spends about 6 steps in 10 on colourings that have a
  symmetry (turning the picture leaves it unchanged), and the rest on
  colourings of any kind, as before. On similar puzzles with known answers
  this was much faster. That does not mean 22 points has an answer.
  To keep your old totals: close the old app, then copy progress_22.json
  from the old folder into this one before you press Start.
  A step can now change several lines at once, so step counts and speeds
  of the two versions are not directly comparable.

What it does
  It tries to colour every line between 22 points red or blue so that no two
  points share 8 red neighbours and no two points share 5 blue neighbours.
  If one such colouring exists, the Ramsey number R(K_2,8 , K_2,5) is 23.
  When this app was written it was known to be 22 or 23. Since then a computer
  proof (see README.md here) says it is 22, so no such colouring exists.

  Finding nothing proves nothing, however long it runs. There is no percent
  done. A score of 0 is a solution; a low score such as 3 or 4 does not mean
  that a solution is near, or that there is one.

Start
  1. Extract the whole zip to a normal folder, such as Documents. Do not run
     it from inside the zip. You need Python 3.8 or newer (from python.org).
  2. Double-click "Quick test (21 points).bat" and press Start. A green
     TEST PASSED bar should appear within about a minute, usually at once.
     This case is already known; it only shows that everything works.
  3. Double-click "Start Hunt 22.bat" (or hunt22.pyw) and press Start.

Pause and close
  Press Pause, or just close the window. Progress is saved both times, and
  every 30 seconds while it runs. Next time it carries on adding to the same
  totals. Each session tries new random colourings; it does not repeat or
  continue the old ones, and nothing is lost by that.
  Three cores leave one free for your own work. You can change it any time.
  The PC is kept awake while it searches, but the screen may turn off.
  Closing a laptop lid, pressing Sleep or a Windows Update restart still
  stops it.

Where the progress is
  progress_22.json, in this folder. To move to another PC, copy the folder.
  If that file is ever damaged, the app keeps a copy and starts from zero.

If it finds one
  It checks the colouring with separate Python code (checker.py), writes
  FOUND_22.txt, stops and shows a big green message. Send FOUND_22.txt to
  Claude before announcing anything. You can check it again yourself with:
      python checker.py FOUND_22.txt

If Windows complains about engine.exe
  engine.exe is the fast part. It is not signed, so SmartScreen may say
  "Windows protected your PC", or an antivirus may block or remove it.
  You do not have to trust it: the full source is engine.cpp. With MinGW-w64
  g++ (for example from MSYS2) you can build your own in this folder:

      g++ -O3 -mavx2 -static -Wa,-muse-unaligned-vector-move -o engine.exe engine.cpp

  Keep the -Wa option: without it, g++ on Windows can produce a program that
  crashes. The engine needs a processor with AVX2 (an i5-6500 has it).
