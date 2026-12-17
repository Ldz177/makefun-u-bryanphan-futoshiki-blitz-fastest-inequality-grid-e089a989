# makefun-u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Ldz177/makefun-u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/Ldz177/makefun-u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

<sub>Entered on [make.fun](https://make.fun/?ref=Ldz177&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>

Fast Futoshiki batch solver in a single `main.py` (Python 3.13, standard
library only).

Algorithm: each cell's candidates are a bitmask. A work queue propagates
singleton elimination through rows/columns and inequality bound trimming
(precomputed keep-masks) through empty cells; hidden singles are then
applied on just the rows/columns that changed, to a fixed point. Search
branches on the cell with the fewest candidates (degree tie-break),
copying the small domain array per node.

Run: `python3 -P -s main.py` reads the single `.in` file in
`$MAKEFUN_INPUT_DIR` (fallback `/input`) and writes the solved grids to
the same-named `.out` in `$MAKEFUN_OUTPUT_DIR` (fallback `/output`).
