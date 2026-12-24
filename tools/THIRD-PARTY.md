# Third-party work used in `tools/`

Source: public repository `macrogrants/skydex` (https://github.com/macrogrants/skydex), files read on 24 December 2026, branch `main`. Its code is under the MIT License (file `LICENSE-CODE`), copied below.

| Our file | Source path in macrogrants/skydex | What was taken |
|---|---|---|
| `tools/splits.py` | `findings/code/gaia-dr4-5098635773927579904-dark-companion/analyze.py`, `orbit.py`, `scan_test.py` | the ideas of split refits, range over all allowed orbits, error raised to the scatter, rivals compared by BIC; written anew |
| `tools/scene.py` | `findings/followups/tic-209451163-duotransit/code/full-frame-dips-and-periods/tesspix.py` | scene of Gaia stars, magnitude formula `Tm`, pointing terms, scattered-light rule |
| `tools/nulls.py` | `findings/followups/tic-375035131/code/harmonic-refit-and-holdout/controls.py` | random wrong answers as noise, errors raised to the scatter |

```
MIT License

Copyright (c) 2026 skydex contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
