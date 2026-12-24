P=/home/user/venv/bin/python; cd /home/user/tess-moving-objects
nice $P /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/t1.py peak 1500 > /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/peak3.log 2>&1
nice $P /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/t2.py peak 22.1 > /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/peak_pred3.log 2>&1
nice $P -m search.test_orbit data/s0019_1_1 341275 20 21 26 32 44 45 46 47 59 60 > /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/rg3.log 2>&1
nice $P -m search.test_orbit /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/s0019_1_2 54598 20 21 26 32 44 45 46 47 59 60 > /tmp/claude-0/-home-user-tess-moving-objects/55a2d672-ed24-5414-8d66-b4102265a03c/scratchpad/bienor3.log 2>&1
