DFA Simulator (tkinter)
=======================

A small Python program that implements a Deterministic Finite Automaton (DFA)
and a simple tkinter GUI to build and simulate DFAs.

Files
- `automata_dfa.py` - DFA backend implementation and an example DFA.
- `gui_dfa.py` - tkinter GUI to build/load a DFA and step/run input strings.

Requirements
- Python 3.6+ (tkinter must be available; it's included with most standard
  Python installations).

How to run
----------

1. From a terminal (Windows PowerShell):

```powershell
python .\gui_dfa.py
```

2. Use the GUI to either "Load Example" or enter your own DFA:

- States: comma-separated (e.g. `q0,q1,q2`)
- Alphabet: comma-separated (e.g. `a,b`)
- Start state: single state name
- Accept states: comma-separated
- Transitions: one per line in the format `src symbol tgt`, for example:
  `q0 a q1`

3. Click "Build DFA" and then provide an input string. You can "Step" to
   consume one character at a time, or "Run" to process the entire string.

Notes
- The DFA implementation will automatically add a dead state if transitions are
  missing, making the transition function total.
- The GUI is intentionally simple and easy to extend.

If you'd like, I can add features such as: saving/loading DFA JSON, a
graphical state diagram, or regex -> DFA construction.
