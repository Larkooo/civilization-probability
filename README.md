# Civilization Probability Calculator

An interactive terminal UI that estimates the probability of a technological civilization like ours emerging in the observable universe.

Goes far beyond the classic Drake Equation — 7 layers, 24 factors, from the scale of the cosmos down to the improbability of science itself.

## Quick Start

```bash
python3 app.py
```

No external dependencies. Pure Python + curses.

## Controls

| Key | Action |
|-----|--------|
| `j` / `k` / `↑` / `↓` | Navigate factors |
| `h` / `l` / `←` / `→` | Decrease / increase value |
| `H` / `L` | Big step decrease / increase |
| `Enter` | Type a custom value |
| `1` / `2` / `3` | Load Pessimistic / Best Guess / Optimistic preset |
| `g` / `G` | Jump to top / bottom |
| `q` | Quit |

## What It Does

Multiplies a chain of conditional probabilities across 7 layers:

| # | Layer | What it covers |
|---|-------|---------------|
| 1 | **Cosmic Scale** | Stars in the universe, suitable star types |
| 2 | **Planetary Conditions** | Habitable zone, mass, moon, magnetics, water, tectonics |
| 3 | **Stellar Stability** | Main-sequence lifetime, orbital stability, bombardment, GRBs |
| 4 | **Abiogenesis** | Prebiotic chemistry, origin of life (the big unknown) |
| 5 | **Complex Life** | Prokaryote survival, eukaryogenesis, multicellularity |
| 6 | **Intelligence** | Big brains, extinction survival, language |
| 7 | **Technology** | Agriculture, science, civilizational survival |

## Key Results

| Scenario | Expected Civilizations | Log₁₀ |
|---|---|---|
| Pessimistic | 7.18 × 10⁻⁴⁰ | -39.1 |
| Best Guess | 5.30 × 10⁻⁵ | -4.3 |
| Optimistic | 3.84 × 10¹⁴ | +14.6 |

The range spans ~54 orders of magnitude, driven almost entirely by our uncertainty about abiogenesis (10⁻⁴⁰ to 10⁻¹).

## Project Structure

```
├── app.py      # curses TUI — the main entry point
├── layers.py   # layer & factor definitions with scientific references
├── calc.py     # computation engine
└── fmt.py      # number formatting utilities
```

## References

- Drake 1961 — the original Drake Equation
- Sandberg, Drexler & Ord 2018 — *Dissolving the Fermi Paradox*
- Scharf & Cronin 2016 — quantifying abiogenesis probability
- Lineweaver & Chopra 2012 — habitability of the Milky Way
- Ord 2020 — *The Precipice* (existential risk estimates)
