# Records the SQL lessons, by driving DB Browser for SQLite on a virtual screen. course-screens.py calls it for scenes with tool 'sql'.
# Needs: sqlitebrowser, xvfb, openbox, xdotool, and the Python packages python-xlib and pillow
# Acts: new (clear and type a query), put (clear and show a query at once), add (type more), run, tab ('Browse Data'), table (choose one in Browse Data), at ([x, y] move the pointer there)
import sys, os, json, time, shutil, subprocess
from PIL import Image
from Xlib import X as X11
from Xlib.display import Display
out, files, only = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H, N = 1800, 884, os.environ.get('SCREEN', '7'); box = f'/tmp/lumora{N}'; work = f'{out}/screens'
shutil.rmtree(box, ignore_errors=True); os.makedirs(f'{box}/sqlitebrowser'); os.makedirs(work, exist_ok=True)
os.environ.update(DISPLAY=f':{N}', XDG_CONFIG_HOME=box, QT_SCALE_FACTOR='1.35', LANG='C.UTF-8')
quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
run = lambda *a: subprocess.run(['timeout', '8', 'xdotool', *map(str, a)], check=False, capture_output=True, text=True).stdout
open(f'{box}/openbox.xml', 'w').write('<openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>')
CONF = '[General]\nfontsize=11\nlanguage=en_US\ntoolbarStyle=0\n[MainWindow]\nopenTabs=structure browser query\n[checkversion]\nenabled=false\n[databrowser]\nfont=Noto Sans\nfontsize=12\n[editor]\nauto_completion=false\nerror_indicators=false\nfont=DejaVu Sans Mono\nfontsize=17\nhorizontal_tiling=false\n'
procs = [subprocess.Popen(['Xvfb', f':{N}', '-screen', '0', '1920x1000x24'], **quiet)]; time.sleep(1)
procs.append(subprocess.Popen(['openbox', '--config-file', f'{box}/openbox.xml'], **quiet)); eye = Display(f':{N}')
TABS = {'Database Structure': (100, 107), 'Browse Data': (262, 107), 'Execute SQL': (402, 107)}
class Scene:
    def __init__(s, d):
        s.key, s.n, s.frames, s.points, s.mute = d['key'], 0, [], [], True
        open(f'{box}/sqlitebrowser/sqlitebrowser.conf', 'w').write(CONF.replace('fontsize=17', f'fontsize={(d["start"] + [17])[2]}')); path = f'{box}/{d["file"]}'; shutil.copy(f'{files}/{d["file"]}', path)
        s.app = subprocess.Popen(['sqlitebrowser', path], **quiet)
        for _ in range(12):
            time.sleep(.5); w = run('search', '--onlyvisible', '--name', 'DB Browser').split()
            if w: break
        time.sleep(2); run('windowmove', w[0], 0, 0, 'windowsize', w[0], W, H); time.sleep(1)
        for _ in range(5): s.click(1789, 97); time.sleep(.35)  # closes the side panels
        s.click(*TABS['Execute SQL']); time.sleep(.5); s.drag(735, 990); s.drag(474, d['start'][1])
        if d['start'][0] != 'Execute SQL': s.click(*TABS[d['start'][0]]); time.sleep(.5)
        else: s.click(900, 300)
        for sec in (0, 1):
            for b, op, arg in d['acts']:
                if (b < 0) == (sec == 0): getattr(s, 'a_' + op)(b, arg)
            if not sec: s.away(); s.points = []; s.mute = False; s.shot(0, 0)
        json.dump({'frames': s.frames, 'points': s.points}, open(f'{work}/{s.key}.json', 'w')); s.app.kill(); time.sleep(.4)
    def settle(s):  # waits until the stop button is grey again
        time.sleep(.6)
        for i in range(12):
            s.away(); r = eye.screen().root.get_image(321, 158, 1, 1, X11.ZPixmap, 0xffffffff).data
            if r[2] - r[1] < 60: break
            run('mousemove', 700 + i, 700); time.sleep(.25)
        else: s.click(321, 158); s.away()  # a long list keeps loading until you stop it
        time.sleep(.3)
    def away(s): run('mousemove', 1900, 990); time.sleep(.25)
    def click(s, x, y): run('mousemove', x, y); time.sleep(.12); run('click', 1); time.sleep(.1)
    def drag(s, y, to, x=904): run('mousemove', x, y, 'mousedown', 1); [run('mousemove', x, y + (to - y) * i / 6) for i in range(1, 7)]; run('mouseup', 1); time.sleep(.3)
    def shot(s, b, sec):
        if s.mute: return
        s.n += 1; img = f'{s.key}-{s.n:03}.jpg'; r = eye.screen().root.get_image(0, 0, W, H, X11.ZPixmap, 0xffffffff)
        Image.frombytes('RGB', (W, H), r.data, 'raw', 'BGRX').save(f'{work}/{img}', quality=90); s.frames.append(dict(b=b, s=round(sec, 3), img=img))
    def keys(s, b, text, t=.1, show=True):
        step = .075 if len(text) < 60 else .05
        for ch in text:
            run('key', 'Return') if ch == '\n' else run('type', '--delay', '0', ch)
            if show: time.sleep(.05); s.shot(b, t); t += step
        if not show: time.sleep(.2); s.shot(b, t)
    def wipe(s): s.click(900, 300); run('key', 'ctrl+a', 'Delete'); s.away()
    def a_new(s, b, text): s.points.append([b, 420, 230]); s.wipe(); s.keys(b, text)
    def a_put(s, b, text): s.wipe(); s.keys(b, text, .3, False)
    def a_add(s, b, text): s.keys(b, text)
    def a_run(s, b, _=0): s.points.append([b, 229, 158]); s.click(229, 158); s.settle(); s.shot(b, .9)
    def a_tab(s, b, name): s.points.append([b, *TABS[name]]); s.click(*TABS[name]); s.away(); time.sleep(.6); s.shot(b, .7)
    def a_table(s, b, name): s.points.append([b, 165, 157]); s.click(165, 157); time.sleep(.3); run('type', name); run('key', 'Return'); s.away(); time.sleep(.6); s.shot(b, .8)
    def a_at(s, b, p): s.points.append([b, *p])
try:
    for d in json.load(open(f'{out}/screens.json')):
        if d.get('tool') == 'sql' and (not only or d['key'] in only): Scene(d); print(d['key'], flush=True)
finally:
    for p in procs[::-1]: p.terminate()
