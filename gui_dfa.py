"""A simple tkinter GUI to build and simulate DFAs.

Features:
- Build DFA from user-provided states, alphabet, start and accept states,
  and a simple transition list format.
- Load an example DFA (strings ending with 'ab').
- Enter an input string, then Step through it or Run fully.
- View current state and acceptance result.

Transition list format (one per line):
    src symbol tgt
Example:
    q0 a q1
    q0 b q0

This uses the `DFA` implementation in `automata_dfa.py`.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional
import sys

from automata_dfa import DFA, example_ends_with_ab


class DFASimulatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('DFA Simulator')
        self.geometry('900x520')

        self.dfa: Optional[DFA] = None

        self._create_widgets()

    def _create_widgets(self):
        # Top frame: inputs
        top = ttk.Frame(self)
        top.pack(fill='x', padx=8, pady=6)

        # Left column: DFA spec
        left = ttk.LabelFrame(top, text='DFA specification')
        left.pack(side='left', fill='both', expand=True, padx=(0,8))

        ttk.Label(left, text='States (comma separated):').pack(anchor='w')
        self.states_entry = ttk.Entry(left)
        self.states_entry.pack(fill='x')

        ttk.Label(left, text='Alphabet (comma separated):').pack(anchor='w', pady=(6,0))
        self.alphabet_entry = ttk.Entry(left)
        self.alphabet_entry.pack(fill='x')

        ttk.Label(left, text='Start state:').pack(anchor='w', pady=(6,0))
        self.start_entry = ttk.Entry(left)
        self.start_entry.pack(fill='x')

        ttk.Label(left, text='Accept states (comma separated):').pack(anchor='w', pady=(6,0))
        self.accept_entry = ttk.Entry(left)
        self.accept_entry.pack(fill='x')

        ttk.Label(left, text='Transitions (one per line: src symbol tgt)').pack(anchor='w', pady=(6,0))
        self.trans_text = tk.Text(left, height=8)
        self.trans_text.pack(fill='both', expand=True)

        btn_row = ttk.Frame(left)
        btn_row.pack(fill='x', pady=(6,0))
        ttk.Button(btn_row, text='Load Example', command=self.load_example).pack(side='left')
        ttk.Button(btn_row, text='Build DFA', command=self.build_dfa).pack(side='left', padx=6)

        # Right column: simulation and display
        right = ttk.LabelFrame(top, text='Simulation')
        right.pack(side='left', fill='both', expand=True)

        ttk.Label(right, text='Input string:').pack(anchor='w')
        self.input_entry = ttk.Entry(right)
        self.input_entry.pack(fill='x')

        sim_row = ttk.Frame(right)
        sim_row.pack(fill='x', pady=(6,0))
        ttk.Button(sim_row, text='Reset', command=self.reset_sim).pack(side='left')
        ttk.Button(sim_row, text='Step', command=self.step_sim).pack(side='left', padx=6)
        ttk.Button(sim_row, text='Run', command=self.run_sim).pack(side='left')

        # status
        status = ttk.Frame(right)
        status.pack(fill='x', pady=(8,0))
        ttk.Label(status, text='Current state:').grid(row=0, column=0, sticky='w')
        self.current_label = ttk.Label(status, text='-')
        self.current_label.grid(row=0, column=1, sticky='w', padx=6)

        ttk.Label(status, text='Accepted?:').grid(row=1, column=0, sticky='w')
        self.accept_label = ttk.Label(status, text='-')
        self.accept_label.grid(row=1, column=1, sticky='w', padx=6)

        ttk.Label(status, text='Position:').grid(row=2, column=0, sticky='w')
        self.position_label = ttk.Label(status, text='0')
        self.position_label.grid(row=2, column=1, sticky='w', padx=6)

        # transition table / debug view
        ttk.Label(right, text='Transition table:').pack(anchor='w', pady=(8,0))
        self.delta_text = tk.Text(right, height=14)
        self.delta_text.pack(fill='both', expand=True)

    # --- actions -------------------------------------------------------------
    def load_example(self):
        dfa = example_ends_with_ab()
        # populate UI
        self.states_entry.delete(0,'end')
        self.states_entry.insert(0, ','.join(sorted([s for s in dfa.states if s != DFA.DEAD])))
        self.alphabet_entry.delete(0,'end')
        self.alphabet_entry.insert(0, ','.join(sorted(dfa.alphabet)))
        self.start_entry.delete(0,'end')
        self.start_entry.insert(0, dfa.start or '')
        self.accept_entry.delete(0,'end')
        self.accept_entry.insert(0, ','.join(sorted(dfa.accept)))

        # transitions
        lines = []
        for s in sorted(dfa.delta.keys()):
            # skip dead state if present in display
            if s == DFA.DEAD:
                continue
            for a, t in sorted(dfa.delta[s].items()):
                lines.append(f"{s} {a} {t}")
        self.trans_text.delete('1.0', 'end')
        self.trans_text.insert('1.0', '\n'.join(lines))

        # set internal dfa
        self.dfa = dfa
        self.update_display()

    def build_dfa(self):
        try:
            states = [s.strip() for s in self.states_entry.get().split(',') if s.strip()]
            alphabet = [a.strip() for a in self.alphabet_entry.get().split(',') if a.strip()]
            start = self.start_entry.get().strip() or None
            accept = [s.strip() for s in self.accept_entry.get().split(',') if s.strip()]

            # parse transitions text
            delta = {}
            for raw in self.trans_text.get('1.0', 'end').splitlines():
                line = raw.strip()
                if not line:
                    continue
                parts = line.split()
                if len(parts) != 3:
                    raise ValueError(f"Invalid transition line: {line!r}. Expected: src symbol tgt")
                src, sym, tgt = parts
                delta.setdefault(src, {})[sym] = tgt

            dfa = DFA(states=states, alphabet=alphabet, delta=delta, start=start, accept=accept)
            self.dfa = dfa
            self.update_display()
            messagebox.showinfo('DFA built', 'DFA built successfully')
        except Exception as e:
            messagebox.showerror('Error', f'Failed to build DFA: {e}')

    def _input_str(self) -> str:
        return self.input_entry.get().strip()

    def reset_sim(self):
        if not self._check_dfa():
            return
        self.dfa.reset()
        self.position_label.config(text='0')
        self.update_display()

    def step_sim(self):
        if not self._check_dfa():
            return
        w = self._input_str()
        pos = int(self.position_label['text'])
        if pos >= len(w):
            messagebox.showinfo('End', 'Already at end of input')
            return
        sym = w[pos]
        nxt = self.dfa.step(sym)
        if nxt is None:
            messagebox.showerror('Error', f'Symbol {sym!r} not in alphabet')
            return
        pos += 1
        self.position_label.config(text=str(pos))
        self.update_display()

    def run_sim(self):
        if not self._check_dfa():
            return
        w = self._input_str()
        res = self.dfa.accepts(w)
        if res is None:
            messagebox.showerror('Error', 'Input contains symbols not in alphabet')
            return
        self.position_label.config(text=str(len(w)))
        self.update_display()
        messagebox.showinfo('Result', f'Input accepted: {res}')

    def update_display(self):
        # update current state
        if self.dfa is None:
            self.current_label.config(text='-')
            self.accept_label.config(text='-')
            self.delta_text.delete('1.0', 'end')
            return
        cur = self.dfa.current if self.dfa.current is not None else '-' 
        self.current_label.config(text=str(cur))

        # compute acceptance for prefix seen so far
        w = self._input_str()
        pos = int(self.position_label['text'])
        prefix = w[:pos]
        accepted = self.dfa.accepts(prefix)
        if accepted is None:
            self.accept_label.config(text='? (bad symbol)')
        else:
            self.accept_label.config(text=str(accepted))

        # show transition table
        lines = []
        for s in sorted(self.dfa.delta.keys()):
            if s == DFA.DEAD:
                continue
            for a in sorted(self.dfa.alphabet):
                t = self.dfa.delta.get(s, {}).get(a, '')
                lines.append(f"{s} --{a}--> {t}")
        self.delta_text.delete('1.0', 'end')
        self.delta_text.insert('1.0', '\n'.join(lines))

    def _check_dfa(self) -> bool:
        if self.dfa is None:
            messagebox.showwarning('No DFA', 'Please build or load a DFA first')
            return False
        return True


def main():
    app = DFASimulatorApp()
    app.mainloop()


if __name__ == '__main__':
    main()
