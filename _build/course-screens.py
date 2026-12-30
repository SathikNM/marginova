# Records the spreadsheet work shown in the lessons, by driving LibreOffice Calc on a virtual screen.
# Needs: libreoffice with python3-uno and libreoffice-gtk3, xvfb, openbox, xdotool, and the Python packages python-xlib and pillow
# Run: python3 course-screens.py OUTDIR FILEDIR [scene keys]     after render-course.mjs script OUTDIR
import sys, os, json, time, shutil, subprocess, uno
from PIL import Image
from Xlib import X as X11
from Xlib.display import Display
from com.sun.star.beans import PropertyValue
out, files, only = sys.argv[1], sys.argv[2], sys.argv[3:]
tools = {d.get('tool') for d in json.load(open(f'{out}/screens.json')) if not only or d['key'] in only} - {None}  # other programs have their own recorder
here = os.path.dirname(os.path.abspath(__file__))
for t in tools: subprocess.run([*(['node', f'{here}/{t}-screens.mjs'] if t in ('py', 'app') else [sys.executable, f'{here}/{t}-screens.py']), *sys.argv[1:]], check=True)
if tools and only: sys.exit()
W, H, TOP, LEFT, N = 1800, 884, 86, 37, os.environ.get('SCREEN', '7'); PORT = 2000 + int(N)
os.environ.update(DISPLAY=f':{N}', SAL_USE_VCLPLUGIN='gtk3', GTK_THEME='Adwaita')
quiet = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
work = f'{out}/screens'; box = f'/tmp/lumora{N}'; os.makedirs(work, exist_ok=True); shutil.rmtree(box, ignore_errors=True); os.makedirs(box)
run = lambda *a: subprocess.run(['timeout', '8', *a], check=False, **quiet)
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
        run('xdotool', 'search', '--name', d['file'], 'windowactivate'); time.sleep(1.2); s.mute = True
        for b, op, arg in [a for a in d['acts'] if a[0] < 0]: getattr(s, 'a_' + op)(b, arg)  # done before the scene starts, not shown
        s.points = []; s.mute = False; s.shot(0, 0)
        for b, op, arg in [a for a in d['acts'] if a[0] >= 0]: getattr(s, 'a_' + op)(b, arg)
        json.dump({'frames': s.frames, 'points': s.points}, open(f'{work}/{s.key}.json', 'w')); s.doc.close(True); time.sleep(.4)
    def do(s, c, *p): disp.executeDispatch(s.ct.Frame, '.uno:' + c, '', 0, p)
    def go(s, r): s.do('GoToCell', prop('ToPoint', r)); time.sleep(.15)
    def shot(s, b, sec):
        if s.mute: return
        s.n += 1; img = f'{s.key}-{s.n:03}.jpg'
        s.eye = s.eye if hasattr(s, 'eye') else Display(f':{N}'); r = s.eye.screen().root.get_image(0, 0, W, H, X11.ZPixmap, 0xffffffff)
        Image.frombytes('RGB', (W, H), r.data, 'raw', 'BGRX').save(f'{work}/{img}', quality=90); s.frames.append(dict(b=b, s=round(sec, 3), img=img))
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
        parts, step = (list(text), .085) if text[0] == '=' or len(text) < 30 else ([w + ' ' for w in text.split(' ')], .15)
        if len(text) > 48 and text[0] == '=': step = .055 if len(text) < 90 else .036  # sentences go in word by word
        for ch in parts: run('xdotool', 'type', '--delay', '0', ch.replace('’', "'")); time.sleep(.07); s.shot(b, t); t += step
        run('xdotool', 'key', 'Return'); time.sleep(.45); s.shot(b, t + .45)
    def a_fill(s, b, r, how='FillRight'): s.go(r); time.sleep(.2); s.points.append([b, *s.spot(r)]); s.shot(b, .6); s.do(how); time.sleep(.4); s.shot(b, 1.3)
    def a_clear(s, b, r): s.go(r); s.do('ClearContents'); time.sleep(.3); s.shot(b, .6)
    def a_down(s, b, r): s.a_fill(b, r, 'FillDown')
    def a_copy(s, b, arg):  # 'C7>C11:C13' or 'December!A5:G20>Ledger!A181'
        a, z = arg.split('>')
        for r, how in ((a, 'Copy'), (z, 'Paste')):
            if '!' in r: t, r = r.split('!'); s.a_tab(b, t)
            s.go(r); time.sleep(.25); s.points.append([b, *s.spot(r)]); s.shot(b, .7 if how == 'Copy' else 1.8); s.do(how); time.sleep(.5); s.shot(b, 1.2 if how == 'Copy' else 2.4); b += .2 if '!' in arg and how == 'Copy' else 0
    def a_pivot(s, b, d):  # one step of building a pivot table. d: src 'Ledger!A4:G180', at 'A4', rows, cols, data, month (serial date) to keep one month
        from com.sun.star.sheet.DataPilotFieldOrientation import ROW, COLUMN, DATA
        from com.sun.star.sheet.GeneralFunction import SUM
        t, r = d['src'].split('!'); sh = s.ct.ActiveSheet; tabs = sh.DataPilotTables
        for n in tabs.ElementNames: tabs.removeByName(n)
        q = tabs.createDataPilotDescriptor(); q.setSourceRange(s.doc.Sheets.getByName(t).getCellRangeByName(r).RangeAddress); q.ShowFilterButton = False; f = q.DataPilotFields
        for k, o in (('rows', ROW), ('cols', COLUMN)):
            for n in d.get(k, []): f.getByName(n).Orientation = o
        f.getByName(d['data']).Orientation = DATA; f.getByName(d['data']).Function = SUM
        if 'month' in d: x = q.FilterDescriptor; c = uno.createUnoStruct('com.sun.star.sheet.TableFilterField'); c.Field = 0; c.IsNumeric = True; c.NumericValue = d['month']; c.Operator = uno.Enum('com.sun.star.sheet.FilterOperator', 'EQUAL'); x.setFilterFields((c,))
        tabs.insertNewByName('Pivot', sh.getCellRangeByName(d['at']).CellAddress, q); o = tabs.getByName('Pivot').OutputRange
        g = sh.getCellRangeByPosition(o.StartColumn, o.StartRow, o.EndColumn, o.EndRow); keys = s.doc.NumberFormats; loc = uno.createUnoStruct('com.sun.star.lang.Locale'); k = keys.queryKey('#,##0;(#,##0);-', loc, False)
        sh.getCellRangeByPosition(o.StartColumn + 1, o.StartRow + 2, o.EndColumn, o.EndRow).NumberFormat = k if k >= 0 else keys.addNew('#,##0;(#,##0);-', loc)
        for i in range(o.StartColumn, o.EndColumn + 1): sh.Columns.getByIndex(i).Width = 3400
        s.go(d['at']); time.sleep(.5); s.points.append([b, *s.spot(d['at'])]); s.shot(b, .6)
    def a_chart(s, b, d):  # draws a chart. d: ranges, box [x, y, w, h] in mm, title, plain (as it comes) or cleaned, kind line | column, lo, hi, step, marks (points with a label), rows (one line per row), legend
        from com.sun.star.drawing.FillStyle import NONE as NOFILL
        sh = s.ct.ActiveSheet; ch = sh.Charts
        k = d.get('name', 'c')  # a sheet can hold more than one chart
        for n in ch.ElementNames:
            if n == k or 'name' not in d: ch.removeByName(n)
        R = uno.createUnoStruct('com.sun.star.awt.Rectangle'); R.X, R.Y, R.Width, R.Height = [v * 100 for v in d['box']]
        ch.addNewByName(k, R, tuple((s.doc.Sheets.getByName(r.split('!')[0]) if '!' in r else sh).getCellRangeByName(r.split('!')[-1]).RangeAddress for r in d['ranges']), True, True); c = ch.getByName(k).EmbeddedObject; c.lockControllers()
        if d.get('kind') == 'line': c.Diagram = c.createInstance('com.sun.star.chart.LineDiagram')
        if d.get('rows'): from com.sun.star.chart.ChartDataRowSource import ROWS; c.Diagram.DataRowSource = ROWS
        c.HasMainTitle = bool(d.get('title')); g = c.Diagram
        if d.get('title'): c.Title.String = d['title']; c.Title.CharHeight = 15; c.Title.CharWeight = 150
        for ax in (g.XAxis, g.YAxis): ax.CharHeight = 9 if d.get('small') else 11
        if d.get('plain'): c.HasLegend = True
        else:
            c.HasLegend = bool(d.get('legend')); g.HasYAxisGrid = False; g.Wall.FillStyle = NOFILL
            if 'hi' in d: g.YAxis.Min, g.YAxis.Max, g.YAxis.StepMain = d['lo'], d['hi'], d['step']
            elif 'lo' in d: g.YAxis.Min = d['lo']
            if d.get('legend'): c.Legend.Alignment = uno.Enum('com.sun.star.chart.ChartLegendPosition', 'BOTTOM'); c.Legend.FillStyle = NOFILL; c.Legend.CharHeight = 11
            g.XAxis.LabelPosition = uno.Enum('com.sun.star.chart.ChartAxisLabelPosition', 'OUTSIDE_START'); g.XAxis.TextRotation = 0
            t = c.getFirstDiagram().CoordinateSystems[0].ChartTypes[0]
            for q, col in zip(t.DataSeries, d.get('colors', [0x2158D9, 0xF0AE1B, 0x8FA0CC])):
                q.Color = col
                if d.get('kind') == 'line': q.LineWidth = 120
                for m in d.get('marks', []): z = q.getDataPointByIndex(m); l = z.Label; l.ShowNumber = True; z.Label = l; z.CharHeight = 15; z.CharWeight = 150
        c.unlockControllers(); time.sleep(.7); s.shot(b, .4)
Scene.first = True
try:
    for d in json.load(open(f'{out}/screens.json')):
        if not only or d['key'] in only: Scene(d); print(d['key'], flush=True)
except Exception:
    import traceback; traceback.print_exc(); sys.stderr.flush(); procs[-1].kill()
finally:
    try: desk.terminate()
    except Exception: pass
    time.sleep(1)
    for p in procs[::-1]: p.terminate()
