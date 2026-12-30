import objs
from objs import *
import json
CID=sys.argv[4]
# id: background, colours, object function, title side (L or R), words. * marks the accent line
D={
'variance':('portal','blue','variance','L','VARIANCE|*ANALYSIS'),
'board':('portal','blue','board','R','BOARD|*REPORTING'),
'ratios':('portal','blue','ratios','L','*FINANCIAL|RATIOS'),
'reporting':('portal','blue','reporting','R','REPORTS|THAT GET|*READ'),
'monthly-report':('portal','blue','monthly_report','L','READ A|*MONTHLY|REPORT'),
'variance-analysis':('portal','blue','variance_analysis','R','WHAT|MOVED|*& WHY'),
'aivariance':('blocks','blue','aivariance','L','VARIANCE|*COMMENTARY|WITH AI'),
'aipack':('blocks','blue','aipack','R','MONTHLY|MANAGEMENT|*PACK|WITH AI'),
'aiboard':('blocks','blue','aiboard','L','BOARD|*PAPERS|WITH AI'),
'aikpi':('blocks','blue','aikpi','R','KPI ANALYSIS|*& EARLY|*WARNINGS'),
'aislides':('blocks','blue','aislides','L','FINANCE|*SLIDES|WITH AI'),
'aistory':('blocks','blue','aistory','R','TURN|NUMBERS|*INTO A STORY'),
'aiannual':('blocks','blue','aiannual','L','READ|*ANNUAL|*REPORTS|WITH AI'),
'budgeting':('sunset','sunset','budgeting','L','BUDGETS|*THAT WORK'),
'forecasting':('sunset','sunset','forecasting','R','ROLLING|*FORECASTS'),
'headcount':('sunset','sunset','headcount','L','HEADCOUNT|*& PAYROLL'),
'revenue':('sunset','sunset','revenue','R','PRICE,|VOLUME|*& MIX'),
'driver-budget':('sunset','sunset','driver_budget','L','BUDGET|FROM|*DRIVERS'),
'aibudget':('sunset','sunset','aibudget','R','BUILD A|*BUDGET|WITH AI'),
'aiforecast':('sunset','sunset','aiforecast','L','*AI|*FORECASTING|METHODS & LIMITS'),
'airevenue':('sunset','sunset','airevenue','R','REVENUE|*FORECASTING|WITH AI'),
'aihead':('sunset','sunset','aihead','L','HEADCOUNT|*PLANNING|WITH AI'),
'aiscenario':('sunset','sunset','aiscenario','R','SCENARIO|*PLANNING|WITH AI'),
'aiprice':('sunset','sunset','aiprice','L','PRICING|*& MARGIN|WITH AI'),
'costs':('vault','green','costs','R','FIND THE|*PROFIT|LEAKS'),
'pricing-margin':('vault','green','pricing_margin','L','PRICING|*& MARGIN'),
'cash-forecasting':('vault','green','cash_forecasting','R','CASH|*FORECASTING'),
'aicash':('vault','green','aicash','L','13-WEEK|*CASH|FORECAST|WITH AI'),
'aiclose':('vault','green','aiclose','R','MONTH-END|*CLOSE|WITH AI'),
'ailate':('vault','green','ailate','L','COLLECT|*LATE|*PAYMENTS|WITH AI'),
'aiinvoice':('vault','green','aiinvoice','R','INVOICE|*PROCESSING|WITH AI'),
'aibankrec':('vault','green','aibankrec','L','BANK|*RECONCILIATION|WITH AI'),
'aiexpense':('vault','green','aiexpense','R','EXPENSE|REVIEW|*& DUPLICATES'),
'aitally':('vault','green','aitally','L','TALLY DATA|*ANALYSIS|WITH AI'),
'aigst':('vault','green','aigst','R','GST|*CHECKS|WITH AI'),
'threestatement':('city','city','threestatement','L','THREE|STATEMENT|*MODELLING'),
'dcf':('city','city','dcf','R','DCF &|*VALUATION'),
'capex':('city','city','capex','L','NPV, IRR|*& PAYBACK'),
'fundraise':('city','city','fundraise','L','STARTUP|*FUNDRAISING'),
'merger':('city','city','merger','R','M&A|*MODELLING'),
'financial-modelling':('city','city','financial_modelling','L','FINANCIAL|*MODELLING'),
'strategy-payback':('city','city','strategy_payback','R','STRATEGY|*& PAYBACK'),
'aithree':('city','city','aithree','R','THREE-|STATEMENT|*MODEL|WITH AI'),
'aipitch':('city','city','aipitch','L','FUNDRAISING|*& PITCH DECK|WITH AI'),
'aicase':('city','city','aicase','R','INVESTMENT|*CASES|WITH AI'),
'aidd':('city','city','aidd','L','M&A DUE|*DILIGENCE|WITH AI'),
'aidcf':('city','city','aidcf','R','DCF|*VALUATION|WITH AI'),
'excel':('blocks','teal','excel','L','*EXCEL|FOR FP&A'),
'excelai':('blocks','teal','excelai','R','*EXCEL|WITH AI'),
'sql':('blocks','teal','sql','L','*SQL|FOR FINANCE'),
'python':('blocks','teal','python','R','*PYTHON|FOR FP&A'),
'dash':('blocks','teal','dash','L','EXCEL|*DASHBOARDS'),
'copilotxl':('blocks','teal','copilotxl','R','*COPILOT|IN EXCEL|FOR FINANCE'),
'aipbi':('blocks','teal','aipbi','L','*POWER BI|WITH AI'),
'aipq':('blocks','teal','aipq','R','*POWER|*QUERY|WITH AI'),
'aisql':('blocks','teal','aisql','R','*SQL|WITH AI|FOR FINANCE'),
'aipython':('blocks','teal','aipython','L','*PYTHON|WITH AI|NO CODING'),
'aisheets':('blocks','teal','aisheets','R','GOOGLE|*SHEETS|WITH GEMINI'),
'aiagents':('blocks','purple','aiagents','R','*AI AGENTS|FOR FINANCE'),
'claude-fpa':('blocks','purple','claude_fpa','L','*CLAUDE|FOR FP&A'),
'checking-ai':('blocks','purple','checking_ai','R','CHECK|WHAT|*AI SAYS'),
'whichai':('blocks','purple','whichai','L','*WHICH AI|FOR WHICH|TASK?'),
'aistudent':('blocks','purple','aistudent','R','*AI FOR|ACCOUNTING|STUDENTS'),
'firstweek':('blocks','purple','firstweek','L','*AI FOR|FINANCE|BEGINNERS'),
'aiflow':('blocks','purple','aiflow','R','*AUTOMATE|FINANCE|WORK WITH AI'),
'aibot':('blocks','purple','aibot','L','BUILD YOUR|FINANCE|*CHATBOT'),
'aiapp':('blocks','purple','aiapp','R','BUILD A|*FINANCE APP|WITHOUT CODE'),
'datasafe':('arches','crimson','datasafe','L','KEEP CLIENT|*DATA SAFE|WITH AI'),
'aiaudit':('arches','crimson','aiaudit','R','*AUDIT|A FINANCIAL|MODEL WITH AI'),
'ailease':('arches','crimson','ailease','L','LEASE &|*CONTRACT|READING WITH AI'),
'aiinternal':('arches','crimson','aiinternal','R','INTERNAL|*AUDIT|WITH AI'),
'aifraud':('arches','crimson','aifraud','L','*FRAUD &|ANOMALIES|WITH AI'),
'aipolicy':('arches','crimson','aipolicy','R','*AI POLICY|& CONTROLS|FOR FINANCE'),
'aiifrs':('arches','crimson','aiifrs','L','IFRS & GAAP|*RESEARCH|WITH AI'),
'saas':('arches','pink','saas','L','SAAS|*METRICS'),
'partner':('arches','pink','partner','R','FINANCE|*BUSINESS|*PARTNER'),
'ecom':('arches','pink','ecom','L','FP&A FOR|*ONLINE|*SHOPS'),
'cfokit':('arches','pink','cfokit','R','FRACTIONAL|*CFO|TOOLKIT'),
'interview':('arches','pink','interview','L','FP&A|*INTERVIEW|PREP'),
'aicfo':('arches','pink','aicfo','R','AI FOR|*CFOs'),
'aifcfo':('arches','pink','aifcfo','L','AI FOR|FRACTIONAL|*CFOs'),
'aijob':('arches','pink','aijob','R','*FINANCE JOBS|& INTERVIEWS|WITH AI'),
'aismall':('arches','pink','aismall','L','SMALL|BUSINESS|*NUMBERS'),
}
if __name__=='__main__':
    kind,pal,fn,side,words=D[CID]; random.seed(CID)
    objs.G.update(mats(pal)); G=objs.G; hx=3.35 if side=='L' else -3.35
    env(kind,G,hx)
    base=.35; dais(hx,-.6,base,G,1.0)
    G_(getattr(objs,fn),(hx,-.9,base+.02),(0,0,-.10 if side=='L' else .10),1.06)
    # words: every line fills the block, small linking lines stay small
    lines=[(w.lstrip('*'),w[0]=='*') for w in words.split('|')]; BW,BH=4.95,4.3
    small=lambda w:w.startswith(('WITH ','FOR ','WITHOUT ')) and w not in('FOR WHICH',) or w in('FROM','READ A','PREP')
    def meas(w):
        c=bpy.data.curves.new('m','FONT'); c.body=w; c.font=font; c.size=1; c.space_character=1.03; o=bpy.data.objects.new('m',c); sc.collection.objects.link(o); bpy.context.view_layer.update(); d=o.dimensions.x; bpy.data.objects.remove(o); return d
    sz=[min(BW/meas(w),1.0 if small(w) else 2.15) for w,_ in lines]; cap=.70; gap=.27
    tot=sum(s*cap for s in sz)+gap*(len(sz)-1)
    if tot>BH:
        f=(BH-gap*(len(sz)-1))/(tot-gap*(len(sz)-1)); mx=max(sz)
        while tot>BH: mx*=.98; sz=[min(s,mx) for s in sz]; tot=sum(s*cap for s in sz)+gap*(len(sz)-1)
    wid=max(s*meas(w) for s,(w,_) in zip(sz,lines)); X=-5.1 if side=='L' else 5.15-wid
    z=2.75+tot/2
    for (w,a),s in zip(lines,sz):
        z-=s*cap; text(w,s*meas(w),-5,z,G['acc'] if a else WHITE,G['side'],.16+.09*min(s,1.6),X,'LEFT'); z-=gap
    box(X+wid/2,-5,z+gap-.28,wid,.08,.05,G['ga'],0)
    if CID.startswith('ai') or 'AI' in words:
        s=1 if side=='L' else -1; spark(hx+s*2.75,-1.6,5.35,.42,G['gs']); spark(hx+s*3.2,-1.6,4.75,.2,G['gs'])
    dust(18,G['gb'])
    ga,gb=G['rim']; soft=lambda c:tuple(.35+.65*v for v in c)
    area((-3 if side=='L' else 3,-14,6),(X+wid/2,-5,3),6,950,(1,.97,.95)); area((hx*.5,-13,8),(hx,-1,2.6),5,1350,(1,.97,.93))
    area((hx+4.5,1.5,6),(hx,-1,2.6),3,850,soft(gb)); area((hx-4.5,1.5,6.5),(hx,-1,2.6),3,850,soft(ga)); area((0,1,10),(0,6,3),8,250 if kind=='sunset' else 800,soft(ga))
    if S: finish()
