import sys, importlib, time, lib
mods = [importlib.import_module(m) for m in sys.argv[1].split(',')]; want = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None
if len(sys.argv) > 3: lib.SPP = int(sys.argv[3]); lib.RES = (560, 350)
S = {}; [S.update(m.S) for m in mods]
for n, (f, bg, k) in S.items():
    if want and n not in want: continue
    t = time.time(); lib.reset(bg, **k); f(); lib.shoot(f'/tmp/scenes/{n}.png'); print(n, round(time.time() - t, 1), flush=True)
