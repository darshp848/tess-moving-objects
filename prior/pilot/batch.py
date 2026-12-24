from run import *
from inject import inject
todo=set(range(4,10))
for _ in range(180):
    for j in sorted(todo):
        p=Path(f'data/blind{j:02}.npz')
        if not p.with_suffix('.json').exists() or not p.exists():continue
        run(p)
        inject(p)
        todo.remove(j)
    if not todo:break
    time.sleep(3)
print('remaining',todo)
