# Records the spreadsheet work shown in the lessons, by driving LibreOffice Calc on a virtual screen.
# Needs: libreoffice with python3-uno and libreoffice-gtk3, xvfb, openbox, xdotool, ffmpeg
# Run: python3 course-screens.py OUTDIR FILEDIR [scene keys]     after render-course.mjs script OUTDIR
import sys, os, json, time, shutil, subprocess, uno
from com.sun.star.beans import PropertyValue
out, files, only = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H, TOP, LEFT, N = 1800, 884, 86, 37, os.environ.get('SCREEN', '7'); PORT = 2000 + int(N)
os.environ.update(DISPLAY=f':{N}', SAL_USE_VCLPLUGIN='gtk3', GTK_THEME='Adwaita')
quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
work = f'{out}/screens'; box = f'/tmp/lumora{N}'; os.makedirs(work, exist_ok=True); shutil.rmtree(box, ignore_errors=True); os.makedirs(box)
run = lambda *a: subprocess.run(a, check=False, **quiet)
procs = [subprocess.Popen(['Xvfb', f':{N}', '-screen', '0', '1920x1000x24'], **quiet)]; time.sleep(1)
open(f'{box}/openbox.xml', 'w').write('<openbox_config xmlns="http://openbox.org/3.4/rc"><applications><application class="*"><decor>no</decor></application></applications></openbox_config>')
procs.append(subprocess.Popen(['openbox', '--config-file', f'{box}/openbox.xml'], **quiet))
procs.append(subprocess.Popen(['soffice', f'-env:UserInstallation=file://{box}/profile', '--norestore', '--nologo', '--nodefault', f'--accept=socket,host=localhost,port={PORT};urp;'], **quiet))
res = uno.getComponentContext(); res = res.ServiceManager.createInstanceWithContext('com.sun.star.bridge.UnoUrlResolver', res)
for _ in range(60):
    try: X = res.resolve(f'uno:socket,host=localhost,port={PORT};urp;StarOffice.ComponentContext'); break
    except Exception: time.sleep(.5)
make = lambda n: X.ServiceManager.createInstanceWithContext(n, X)
desk, disp = make('com.sun.star.frame.Desktop'), make('com.sun.star.frame.DispatchHelper')
def prop(n, v): p = PropertyValue(); p.Name, p.Value = n, v; return p
conf = make('com.sun.star.configuration.ConfigurationProvider').createInstanceWithArguments('com.sun.star.configuration.ConfigurationUpdateAccess', (prop('nodepath', '/org.openoffice.Office.Calc/Formula/Syntax'),))
conf.setPropertyValue('Grammar', 1); conf.commitChanges()  # sheet references written the Excel way
class Scene:
    def __init__(s, d):
        s.key, s.n, s.frames, s.points = d['key'], 0, [], []
        path = f'{box}/{d["file"]}'; shutil.copy(f'{files}/{d["file"]}', path)
        s.doc = desk.loadComponentFromURL('file://' + path, '_blank', 0, ()); s.ct = s.doc.CurrentController; time.sleep(1.5)
        for b in ('standardbar', 'formatobjectbar'): s.ct.Frame.LayoutManager.hideElement('private:resource/toolbar/' + b)
        s.ct.Frame.ContainerWindow.setPosSize(0, 0, W, H, 15)
        if Scene.first: s.do('Sidebar'); Scene.first = False
        sheet, cell, s.zoom = d['start']
        for x in s.doc.Sheets.ElementNames: s.ct.setActiveSheet(s.doc.Sheets.getByName(x)); s.ct.setPropertyValue('ZoomType', 3); s.ct.setPropertyValue('ZoomValue', s.zoom)
        s.ct.setActiveSheet(s.doc.Sheets.getByName(sheet)); s.go(cell); run('xdotool', 'mousemove', '1900', '990'); time.sleep(.3)
        run('xdotool', 'search', '--name', d['file'], 'windowactivate', '--sync'); time.sleep(1.2); s.shot(0, 0)
        for b, op, arg in d['acts']: getattr(s, 'a_' + op)(b, arg)
        json.dump({'frames': s.frames, 'points': s.points}, open(f'{work}/{s.key}.json', 'w')); s.doc.close(True); time.sleep(.4)
    def do(s, c, *p): disp.executeDispatch(s.ct.Frame, '.uno:' + c, '', 0, p)
    def go(s, r): s.do('GoToCell', prop('ToPoint', r)); time.sleep(.15)
    def shot(s, b, sec):
        s.n += 1; img = f'{s.key}-{s.n:03}.jpg'
        run('ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-draw_mouse', '0', '-video_size', f'{W}x{H}', '-i', f':{N}', '-frames:v', '1', '-q:v', '2', f'{work}/{img}'); s.frames.append(dict(b=b, s=round(sec, 3), img=img))
    def spot(s, r):
        sh = s.ct.ActiveSheet; c = sh.getCellRangeByName(r.split(':')[-1]); k = s.zoom / 100 * 96 / 2540; a = c.RangeAddress; x, y = c.Position.X, c.Position.Y
        pane = s.ct.getByIndex(s.ct.Count - 1); fx, fy = (s.ct.SplitColumn, s.ct.SplitRow) if s.ct.hasFrozenPanes() else (0, 0); at = lambda col, row: sh.getCellByPosition(col, row).Position
        if a.StartColumn >= fx: x -= at(pane.FirstVisibleColumn, 0).X - at(fx, 0).X
        if a.StartRow >= fy: y -= at(0, pane.FirstVisibleRow).Y - at(0, fy).Y
        return [round(LEFT + (x + c.Size.Width * .55) * k), round(TOP + (y + c.Size.Height * .5) * k)]
    def a_go(s, b, r): s.go(r); time.sleep(.25); s.points.append([b, *s.spot(r)]); s.shot(b, .6)
    a_range = a_go
    def a_tab(s, b, name):
        names = list(s.doc.Sheets.ElementNames); s.ct.setActiveSheet(s.doc.Sheets.getByName(name)); time.sleep(.4); x = 143
        for n in names[:names.index(name)]: x += 27 + len(n) * 7.2
        s.points.append([b, round(x + 8 + len(name) * 3.6), 850]); s.shot(b, .6)
    def a_type(s, b, text):
        t = .1
        for ch in text: run('xdotool', 'type', '--delay', '0', ch); time.sleep(.07); s.shot(b, t); t += .085
        run('xdotool', 'key', 'Return'); time.sleep(.45); s.shot(b, t + .45)
    def a_fill(s, b, r): s.go(r); time.sleep(.2); s.shot(b, .5); s.do('FillRight'); time.sleep(.4); s.shot(b, 1.2)
Scene.first = True
try:
    for d in json.load(open(f'{out}/screens.json')):
        if not only or d['key'] in only: Scene(d); print(d['key'], flush=True)
finally:
    try: desk.terminate()
    except Exception: pass
    time.sleep(1)
    for p in procs[::-1]: p.terminate()
