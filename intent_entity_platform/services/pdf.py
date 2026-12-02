"""ReportLab report rendering for CITE (moved out of server.py)."""
import datetime
import io
import json
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, KeepTogether, PageBreak, HRFlowable)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus.tableofcontents import TableOfContents
from ..constants import PRODUCT_NAME, PRODUCT_LONG_NAME, APP_VERSION, TOTAL_MODULES

_PDF_HAS_SEGOE=False
_PDF_MONO='Courier'
try:
    _segoe=os.path.join(os.environ.get('WINDIR',r'C:\Windows'),'Fonts')
    if os.path.exists(os.path.join(_segoe,'segoeui.ttf')):
        pdfmetrics.registerFont(TTFont('SegoeUI',os.path.join(_segoe,'segoeui.ttf')))
        pdfmetrics.registerFont(TTFont('SegoeUI-Bold',os.path.join(_segoe,'segoeuib.ttf')))
        _PDF_HAS_SEGOE=True
    if os.path.exists(os.path.join(_segoe,'consola.ttf')):
        pdfmetrics.registerFont(TTFont('Consolas',os.path.join(_segoe,'consola.ttf')))
        _PDF_MONO='Consolas'
except Exception:
    pass

def _F(bold=False):
    if _PDF_HAS_SEGOE:
        return 'SegoeUI-Bold' if bold else 'SegoeUI'
    return 'Helvetica-Bold' if bold else 'Helvetica'

_MODULE_NAMES={
    'M01':'SERP & Knowledge Graph','M02':'GEO & AEO Simulator','M03':'Semantic Structure & Schema',
    'M04':'E-E-A-T Gap Profiler','M05':'Internal Link & Cannibalization','M06':'Fluff & Cliche Decoder',
    'M07':'Citation & Source Verifier','M08':'Multimodal Asset Blueprint','M09':'GEO Tracker',
    'M10':'CSR Simulator','M11':'RAG Tester','M12':'Brand Compliance Engine','M13':'Schema Payload Generator',
    'M14':'Intent & Bounce Predictor','M15':'Content Decay Engine','M16':'CDN Edge Previewer',
    'M17':'A/B Testing Engine','M18':'Indexing Sentinel','M19':'Localization Sync',
    'M20':'Digital PR Engine','M21':'DOM Inspector','M22':'Live LLM Citation Tester'
}

def _esc_pdf(s):
    return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

def _pretty(k):
    return _esc_pdf(str(k).replace('_',' ').replace('-',' ')).title()

def _txt(x,limit=160):
    if isinstance(x,(dict,list)):
        try: x=json.dumps(x,ensure_ascii=False)[:limit]
        except Exception: x=str(x)
    s=_esc_pdf(x)
    if len(s)>limit: s=s[:limit]+'...'
    return s

def _make_styles():
    reg=_F(False); regb=_F(True)
    return {
        'title':ParagraphStyle('t',fontName=regb,fontSize=26,leading=32,textColor=HexColor('#ffffff'),spaceAfter=2),
        'tbrand':ParagraphStyle('tb',fontName=reg,fontSize=10,leading=14,textColor=HexColor('#c7d2fe'),spaceAfter=4),
        'cover_sub':ParagraphStyle('cs',fontName=reg,fontSize=11,leading=16,textColor=HexColor('#e0e7ff'),spaceAfter=4),
        'sub':ParagraphStyle('sub',fontName=reg,fontSize=9,leading=13,textColor=HexColor('#415070'),spaceAfter=2),
        'h2':ParagraphStyle('h2',fontName=regb,fontSize=16,leading=20,textColor=_INK,spaceBefore=8,spaceAfter=4),
        'h3':ParagraphStyle('h3',fontName=regb,fontSize=11.5,leading=15,textColor=_BRAND,spaceBefore=10,spaceAfter=3),
        'h4':ParagraphStyle('h4',fontName=regb,fontSize=9.5,leading=13,textColor=_ACCENT,spaceBefore=7,spaceAfter=2),
        'body':ParagraphStyle('body',fontName=reg,fontSize=9.2,leading=13.5,textColor=_TXT_DARK,spaceAfter=4,splitLongWords=1),
        'cell':ParagraphStyle('cell',fontName=reg,fontSize=8.2,leading=11.5,textColor=_TXT_DARK,splitLongWords=1),
        'cellb':ParagraphStyle('cellb',fontName=regb,fontSize=8.4,leading=11.5,textColor=_INK,splitLongWords=1),
        'th':ParagraphStyle('th',fontName=regb,fontSize=8,leading=11,textColor=HexColor('#ffffff'),splitLongWords=1),
        'note':ParagraphStyle('note',fontName=reg,fontSize=7.8,leading=10,textColor=_TXT_MUT,spaceBefore=3),
        'statlbl':ParagraphStyle('sl',fontName=reg,fontSize=7.5,leading=9.5,textColor=_TXT_MUT,alignment=1),
        'statval':ParagraphStyle('sv',fontName=regb,fontSize=17,leading=21,textColor=_BRAND,alignment=1),
        'raw':ParagraphStyle('raw',fontName=_PDF_MONO,fontSize=6,leading=7.5,textColor=HexColor('#374151'),splitLongWords=1),
        'toc':ParagraphStyle('toc',fontName=reg,fontSize=9.5,leading=16,textColor=_TXT_DARK,leftIndent=4),
        'tocc':ParagraphStyle('tocc',fontName=regb,fontSize=12,leading=18,textColor=_INK),
        'TOCHeading1':ParagraphStyle(name='TOCHeading1',fontName=regb,fontSize=12.5,leading=17,textColor=_BRAND),
    }

# ---- Professional design system (slate + indigo + refined accents) ----
_INK=HexColor('#0f172a')            # near-black slate for headings
_TXT_DARK=HexColor('#1e293b')       # body ink
_TXT_MUT=HexColor('#64748b')        # muted label text
_BRAND=HexColor('#4f46e5')          # indigo-600 primary
_BRAND_DARK=HexColor('#3730a3')     # indigo-700
_BRAND_LIGHT=HexColor('#eef2ff')    # indigo-50 panel fill
_ACCENT=HexColor('#0891b2')         # cyan-600 secondary
_OK_GREEN=HexColor('#16a34a')
_WARN_AMBER=HexColor('#d97706')
_ERR_RED=HexColor('#dc2626')
_NAVY=HexColor('#0f172a')           # cover hero navy
_NAVY2=HexColor('#1e293b')          # secondary navy band
_TBL_HEAD=HexColor('#4338ca')       # indigo-700 header
_TBL_LINE=HexColor('#e2e8f0')       # slate-200 hairline
_TBL_ALT=HexColor('#f8fafc')        # slate-50 zebra
_CARD_BG=HexColor('#ffffff')
_CARD_BORDER=HexColor('#e2e8f0')
_GOLD=HexColor('#f59e0b')           # accent highlight

def _status_color(val):
    s=str(val).upper()
    if 'CRITICAL' in s or 'ERROR' in s or 'FAILED' in s or 'INVALID' in s or 'BROKEN' in s or 'MISSING' in s or 'NOT' in s:
        return HexColor('#dc2626')
    if 'HIGH' in s or 'RISK' in s or 'POOR' in s:
        return HexColor('#d97706')
    if 'LOW' in s or 'OK' in s or 'PASS' in s or 'VALID' in s or 'MINIMAL' in s or 'GOOD' in s:
        return HexColor('#059669')
    if 'MEDIUM' in s or 'MODERATE' in s:
        return HexColor('#ca8a04')
    return HexColor('#1f2937')

def _priority_tag(val):
    s=str(val).upper()
    if s=='CRITICAL': return HexColor('#dc2626')
    if s=='HIGH': return HexColor('#d97706')
    if s=='MEDIUM': return HexColor('#ca8a04')
    if s=='LOW': return HexColor('#059669')
    return HexColor('#1f2937')

def _pdf_footer(canvas,doc):
    canvas.saveState()
    page_h=doc.pagesize[1]
    # top accent rule
    canvas.setStrokeColor(HexColor('#e2e8f0')); canvas.setLineWidth(0.6)
    canvas.line(doc.leftMargin,page_h-doc.topMargin-1,doc.width+doc.leftMargin,page_h-doc.topMargin-1)
    # footer band
    canvas.setFillColor(HexColor('#f1f5f9'))
    canvas.rect(doc.leftMargin-6,doc.bottomMargin-26,doc.width+12,26,stroke=0,fill=1)
    canvas.setStrokeColor(_BRAND); canvas.setLineWidth(1.6)
    canvas.line(doc.leftMargin-6,doc.bottomMargin-0,doc.width+doc.leftMargin+6,doc.bottomMargin-0)
    canvas.setFont(_F(False),7)
    canvas.setFillColor(_TXT_MUT)
    canvas.drawString(doc.leftMargin,doc.bottomMargin-16,
                      f'{PRODUCT_LONG_NAME}  \u00b7  Real-Time {TOTAL_MODULES}-Module Analysis')
    canvas.drawRightString(doc.width+doc.leftMargin,doc.bottomMargin-16,'Page %d'%(doc.page))
    canvas.restoreState()

def _cover_page(canvas,doc,title,mode,target,brand,now,exec_stats):
    canvas.saveState()
    w,h=doc.pagesize
    # ---- Full-bleed hero: layered navy bands with a clean angled accent ----
    canvas.setFillColor(_NAVY)
    canvas.rect(0,h-235,w,235,stroke=0,fill=1)
    canvas.setFillColor(_NAVY2)
    canvas.rect(0,h-235,w,235,stroke=0,fill=1)
    # diagonal indigo slash (modern geometric accent)
    p=canvas.beginPath()
    p.moveTo(0,h-235); p.lineTo(w,h-196); p.lineTo(w,h-226); p.lineTo(0,h-265); p.close()
    canvas.setFillColor(_BRAND_DARK); canvas.drawPath(p,stroke=0,fill=1)
    p2=canvas.beginPath()
    p2.moveTo(0,h-262); p2.lineTo(w,h-223); p2.lineTo(w,h-230); p2.lineTo(0,h-269); p2.close()
    canvas.setFillColor(_BRAND); canvas.drawPath(p2,stroke=0,fill=1)
    # subtle grid dots (professional texture, not childish circles)
    canvas.setFillColor(HexColor('#334155'))
    for gx in range(int(40),int(w-20),44):
        for gy in range(int(h-205),int(h-40),40):
            canvas.circle(gx,gy,1.1,stroke=0,fill=1)
    # gold accent line
    canvas.setFillColor(_GOLD)
    canvas.rect(40,h-198,w-80,3,stroke=0,fill=1)
    # Brand wordmark
    canvas.setFont(_F(True),8); canvas.setFillColor(HexColor('#a5b4fc'))
    canvas.drawString(40,h-150,'INTENT  \u00b7  ENTITY  \u00b7  SEMANTIC INTELLIGENCE PLATFORM')
    # Title block
    canvas.setFont(_F(True),30); canvas.setFillColor(HexColor('#ffffff'))
    canvas.drawString(40,h-178,'Content Intelligence Report')
    canvas.setFont(_F(False),12.5); canvas.setFillColor(HexColor('#c7d2fe'))
    canvas.drawString(40,h-198,'Real-Time 22-Module Analysis  \u00b7  Generated: %s'%now)
    # ---- Body metadata as clean label/value rows ----
    y=h-268
    def meta_line(label,val,yloc):
        canvas.setFillColor(_BRAND)
        canvas.rect(40,yloc-4,4,26,stroke=0,fill=1)
        canvas.setFont(_F(True),7); canvas.setFillColor(_TXT_MUT)
        canvas.drawString(54,yloc+13,label.upper())
        canvas.setFont(_F(False),11.5); canvas.setFillColor(_TXT_DARK)
        canvas.drawString(54,yloc-1,(val or 'N/A')[:90])
    meta_line('Analysis Mode',mode,y); y-=46
    meta_line('Target',target,y); y-=46
    meta_line('Brand',brand or 'N/A',y); y-=46
    meta_line('Modules Executed',str(exec_stats[0])+' of 22',y)
    # ---- Stat cards strip (clean white cards, colored top rule) ----
    cards=[('Modules',exec_stats[0],_BRAND),
           ('Critical',exec_stats[1],_ERR_RED),
           ('High Priority',exec_stats[2],_WARN_AMBER),
           ('Recommendations',exec_stats[3],_OK_GREEN)]
    cw=(w-80-3*16)/4
    for i,(lbl,val,col) in enumerate(cards):
        x=40+i*(cw+16)
        canvas.setFillColor(_CARD_BG)
        canvas.roundRect(x,56,cw,66,8,stroke=0,fill=1)
        canvas.setStrokeColor(_CARD_BORDER); canvas.setLineWidth(0.8)
        canvas.roundRect(x,56,cw,66,8,stroke=1,fill=0)
        canvas.setFillColor(col)
        canvas.roundRect(x,56,cw,4,2,stroke=0,fill=1)
        canvas.setFont(_F(True),22); canvas.setFillColor(_INK)
        canvas.drawCentredString(x+cw/2,92,str(val))
        canvas.setFont(_F(False),7.5); canvas.setFillColor(_TXT_MUT)
        canvas.drawCentredString(x+cw/2,76,lbl.upper())
    # Footnote
    canvas.setFillColor(_ACCENT)
    canvas.roundRect(40,22,w-80,22,5,stroke=0,fill=1)
    canvas.setFont(_F(False),7.0); canvas.setFillColor(HexColor('#ecfeff'))
    canvas.drawString(50,28,'All module outputs derive from live research: SERP, Wikidata, Wayback Machine, competitor analysis, HTTP, structured data & verified statistics.')
    canvas.restoreState()

def _section_banner(story,styles,no,title):
    nos=ParagraphStyle('n',fontName=_F(True),fontSize=12,textColor=HexColor('#ffffff'))
    tits=ParagraphStyle('t2',fontName=_F(True),fontSize=14,leading=18,textColor=HexColor('#ffffff'))
    t=Table([[Paragraph('<font color="#ffffff">%s</font>'%_esc_pdf(no),nos),
              Paragraph('<font color="#ffffff">%s</font>'%_esc_pdf(title),tits)]],
        colWidths=[34,None],hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(0,0),_BRAND_DARK),
                           ('BACKGROUND',(1,0),(1,0),_BRAND),
                           ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                           ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9),
                           ('LEFTPADDING',(0,0),(0,0),0),('LEFTPADDING',(1,0),(1,0),12),
                           ('RIGHTPADDING',(0,0),(-1,-1),12),
                           ('BOX',(0,0),(-1,-1),0.5,HexColor('#312e81'))]))
    story.append(t)
    story.append(Spacer(1,8))

def _add_heading(story,styles,text,kind='h2'):
    story.append(KeepTogether([Paragraph(text,styles[kind])]))

def _add_table(story,rows,styles,width,maxrows=40):
    if not rows: return
    keys=[];seen=set()
    for r in rows:
        if isinstance(r,dict):
            for k in r:
                if k not in seen: seen.add(k); keys.append(k)
    if not keys:
        for i in rows[:maxrows]:
            story.append(Paragraph('&#8226; '+_txt(i),styles['body']))
        return
    all_keys=keys
    if len(keys)>6: keys=keys[:6]
    data=[[Paragraph(_pretty(k),styles['th']) for k in keys]]
    cell_texts={k:[] for k in keys}
    for r in rows[:maxrows]:
        rowcells=[]
        for k in keys:
            v=r.get(k,'')
            cell_texts[k].append(_txt(v))
            p=ParagraphStyle('c',fontName=_F(False),fontSize=8.2,leading=11.5,textColor=_status_color(v) if isinstance(v,str) and len(str(v))<40 else _TXT_DARK,splitLongWords=1)
            rowcells.append(Paragraph(_txt(v),p))
        data.append(rowcells)
    # Proportional column widths: weight by content length (min 15%, max 40%)
    lengths=[max(len(_pretty(keys[i])), max((len(t) for t in cell_texts[keys[i]]), default=0)) for i in range(len(keys))]
    total=sum(lengths) or 1
    col_widths=[max(width*0.12, min(width*0.42, width*(l/total))) for l in lengths]
    # Normalize so the total exactly equals the available width
    scale=width/sum(col_widths)
    col_widths=[w*scale for w in col_widths]
    t=Table(data,repeatRows=1,colWidths=col_widths,hAlign='LEFT')
    cmds=[
        ('GRID',(0,0),(-1,-1),0.4,_TBL_LINE),
        ('BACKGROUND',(0,0),(-1,0),_TBL_HEAD),
        ('VALIGN',(0,0),(-1,-1),'TOP'),
        ('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
        ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
        ('LINEBELOW',(0,0),(-1,0),1.2,_BRAND_DARK),
    ]
    for i in range(1,len(data)):
        if i%2==0:
            cmds.append(('BACKGROUND',(0,i),(-1,i),_TBL_ALT))
    t.setStyle(TableStyle(cmds))
    story.append(t)
    notes=[]
    if len(rows)>maxrows:
        notes.append('+ %d more rows (full data in appendix)'%(len(rows)-maxrows))
    if len(all_keys)>len(keys):
        notes.append('+ %d more fields (in appendix)'%(len(all_keys)-len(keys)))
    if notes:
        story.append(Paragraph(' &nbsp; '.join(notes),styles['note']))

def _add_kv(story,styles,items,width):
    rows=[]
    for k,v in items:
        lbl=Paragraph(_pretty(k),ParagraphStyle('l',fontName=_F(True),fontSize=8,leading=11,textColor=_TXT_DARK))
        valp=ParagraphStyle('v',fontName=_F(False),fontSize=8.4,leading=11.5,textColor=_status_color(v) if isinstance(v,str) and len(str(v))<40 else _TXT_DARK,splitLongWords=1)
        val=Paragraph(_txt(v),valp)
        rows.append([lbl,val])
    t=Table(rows,colWidths=[width*0.38,width*0.62],hAlign='LEFT')
    cmds=[('GRID',(0,0),(-1,-1),0.4,_TBL_LINE),
          ('VALIGN',(0,0),(-1,-1),'TOP'),
          ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6),
          ('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4),
          ('BACKGROUND',(0,0),(0,-1),HexColor('#f8fafc'))]
    t.setStyle(TableStyle(cmds))
    story.append(t)

def _add_content(story,data,styles,depth=0,width=0):
    if depth>5: return
    if isinstance(data,dict):
        scalars=[];nested=[];lists=[];tail=[]
        for k,v in data.items():
            if k in ('raw_html','page_text','recommendation_playbook','score_benchmarks','live_verified_statistics'): continue
            if k in ('recommendations','implementation_steps','where_to_add'):
                tail.append((k,v)); continue
            if isinstance(v,dict): nested.append((k,v))
            elif isinstance(v,list): lists.append((k,v))
            else: scalars.append((k,v))
        if scalars:
            _add_kv(story,styles,scalars,width or _DEFAULT_PDF_WIDTH)
            story.append(Spacer(1,4))
        for k,v in lists:
            if v and all(isinstance(x,dict) for x in v):
                _add_heading(story,styles,_pretty(k),'h3')
                _add_table(story,v,styles,width or _DEFAULT_PDF_WIDTH)
            else:
                _add_heading(story,styles,_pretty(k),'h3')
                for item in v:
                    story.append(Paragraph('&#8226; '+_txt(item),styles['body']))
        for k,v in nested:
            if depth>=3:
                _add_heading(story,styles,_pretty(k),'h4')
                _add_kv(story,styles,list(v.items()),width or _DEFAULT_PDF_WIDTH)
            else:
                _add_heading(story,styles,_pretty(k),'h3')
                _add_content(story,v,styles,depth+1,width or _DEFAULT_PDF_WIDTH)
        for k,v in tail:
            if isinstance(v,list) and v and all(isinstance(x,dict) for x in v):
                _add_heading(story,styles,_pretty(k),'h3')
                _add_table(story,v,styles,width or _DEFAULT_PDF_WIDTH)
            elif isinstance(v,list):
                _add_heading(story,styles,_pretty(k),'h3')
                for item in v:
                    story.append(Paragraph('&#8226; '+_txt(item),styles['body']))
            else:
                _add_heading(story,styles,_pretty(k),'h3')
                _add_kv(story,styles,list(v.items()),width or _DEFAULT_PDF_WIDTH)
    elif isinstance(data,list):
        for item in data:
            if isinstance(item,dict):
                _add_kv(story,styles,list(item.items()),width or _DEFAULT_PDF_WIDTH)
            else:
                story.append(Paragraph('&#8226; '+_txt(item),styles['body']))
    else:
        story.append(Paragraph(_txt(data),styles['body']))

def _add_section(story,styles,title,data,width=0):
    story.append(KeepTogether([Paragraph(title,styles['h2']),
                               HRFlowable(width='100%',thickness=1.2,color=_BRAND,spaceBefore=2,spaceAfter=8)]))
    if isinstance(data,dict) and not data:
        story.append(Paragraph('<i>No data produced for this section.</i>',styles['note']))
    else:
        _add_content(story,data,styles,width=width or _DEFAULT_PDF_WIDTH)

def _add_raw_json(story,styles,raw):
    if not raw: return
    lines=raw.split('\n')
    chunks=[];cur=''
    for ln in lines:
        if cur and len(cur)+len(ln)+1>3200:
            chunks.append(cur);cur=ln
        else:
            cur=(cur+'\n'+ln) if cur else ln
    if cur: chunks.append(cur)
    for chunk in chunks:
        story.append(Paragraph(_esc_pdf(chunk).replace('\n','<br/>'),styles['raw']))
        story.append(Spacer(1,4))

_DEFAULT_PDF_WIDTH=440  # thread-safe fallback; real width passed explicitly per-report


class _TocDocTemplate(SimpleDocTemplate):
    """SimpleDocTemplate that registers headings into a TableOfContents."""
    def afterFlowable(self, flowable):
        if isinstance(flowable,Paragraph):
            style=flowable.style.name if flowable.style else ''
            if style=='TOCHeading1':
                self.notify('TOCEntry',(0,flowable.getPlainText(),self.page))

def _make_toc():
    toc=TableOfContents()
    toc.levelStyles=[ParagraphStyle(name='TOCHeading1',fontName=_F(True),fontSize=10.5,leading=17,textColor=_TXT_DARK)]
    toc.dotsMinLevel=0
    return toc

def _bench_target(b):
    """Format a benchmark target for PDF display."""
    try:
        t=b.get('target')
        if t is None: return 'N/A'
        if b.get('scale')=='0-100':
            return '%g'%t
        return ('%g'%t) if t>1.5 else ('%d%%'%round(t*100))
    except Exception:
        return 'N/A'

def build_report_pdf(results, narrative_only=False):
    if not results: results={}
    try:
        narrative_only = bool(results.pop('_narrative_only', narrative_only))
    except Exception:
        pass
    buf=io.BytesIO()
    styles=_make_styles()
    doc=_TocDocTemplate(buf,pagesize=A4,leftMargin=16*mm,rightMargin=16*mm,topMargin=18*mm,bottomMargin=32*mm,
                         title=f'{PRODUCT_NAME} Intelligence Report',author=PRODUCT_LONG_NAME,
                          subject=f'{TOTAL_MODULES}-Module Content Analysis Report')
    # thread-safe: local width only (no globals)
    # Reportlab's default frame applies 6pt left + 6pt right padding, so the
    # usable width for flowables is doc.width - 12. Sizing tables to doc.width
    # made every table 12pt too wide and overflow the right margin.
    usable_width=doc.width - 12
    story=[]
    blueprint=results.get('blueprint') or {}
    module_results=results.get('module_results') or {}
    url_data=results.get('_url_data') or {}
    now=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    mode='URL Analysis' if url_data else 'Keyword / Manual Analysis'
    target=url_data.get('url') or results.get('entity') or results.get('seed') or 'N/A'
    brand=results.get('brand') or ''
    es=(blueprint.get('executive_summary') or {})
    exec_stats=(es.get('total_modules_executed') or len(module_results),es.get('critical_issues_count') or 0,es.get('high_priority_count') or 0,es.get('total_recommendations') or 0)

    # ---- Cover page (drawn via canvas; story starts on page 2) ----
    def _first_page(canvas,doc):
        _cover_page(canvas,doc,'',mode,target,brand,now,exec_stats)

    # ---- Table of Contents page (page 2: page 1 is the canvas-drawn cover) ----
    story.append(PageBreak())
    story.append(Paragraph('Contents',styles['tocc']))
    story.append(HRFlowable(width='100%',thickness=1.6,color=_BRAND,spaceBefore=2,spaceAfter=10))
    toc=_make_toc()
    story.append(toc)
    story.append(Spacer(1,16))
    meta=results.get('blueprint',{}).get('blueprint_metadata',{})
    _add_kv(story,styles,[
        ('Generated',now),('Mode',mode),('Target',target),('Brand',brand or 'N/A'),
        ('Locale',meta.get('target_locale','en-US')),('Entity',meta.get('target_entity','')),
        ('Query',meta.get('target_query','')),('Competitors Analyzed',results.get('analysis_metadata',{}).get('competitors_analyzed',0)),
        ('SERP Results Fetched',results.get('analysis_metadata',{}).get('serp_results_fetched',0)),
        ('Modules Completed',es.get('total_modules_executed') or len(module_results)),
    ],usable_width)
    story.append(PageBreak())

    # ---- 1. Executive Summary ----
    story.append(Paragraph('1. Executive Summary',styles['TOCHeading1']))
    story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
    stats=[('Modules Executed',es.get('total_modules_executed') or len(module_results),_BRAND),
           ('Critical Issues',es.get('critical_issues_count') or 0,_ERR_RED),
           ('High Priority',es.get('high_priority_count') or 0,_WARN_AMBER),
           ('Recommendations',es.get('total_recommendations') or 0,_OK_GREEN)]
    tw=usable_width/len(stats)
    tdata=[]
    row1=[];row2=[]
    for lbl,val,col in stats:
        row1.append(Paragraph(_esc_pdf(lbl),styles['statlbl']))
        row2.append(Paragraph('<font color="#ffffff"><b>%s</b></font>'%_esc_pdf(str(val)),styles['statval']))
    tdata=[row1,row2]
    t=Table(tdata,colWidths=[tw]*len(stats),hAlign='LEFT')
    cmds=[('VALIGN',(0,0),(-1,-1),'MIDDLE'),
          ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),8),
          ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),6)]
    for i,(lbl,val,col) in enumerate(stats):
        cmds.append(('BACKGROUND',(i,1),(i,1),col))
        cmds.append(('BACKGROUND',(i,0),(i,0),HexColor('#f1f5f9')))
        cmds.append(('LINEBELOW',(i,0),(i,0),3,col))
    t.setStyle(TableStyle(cmds))
    story.append(t)
    story.append(Spacer(1,10))
    _section_banner(story,styles,'1','Executive Summary')
    _add_section(story,styles,'',es,width=usable_width)
    story.append(PageBreak())

    # ---- 2-6 blueprint sections ----
    secs=[('output_1_editorial_blueprint','2','Editorial & Writing Blueprint'),
          ('output_2_geo_optimization','3','GEO & AEO Optimization'),
          ('output_3_technical_payload','4','Technical Payload'),
          ('output_4_cdn_deployment','5','CDN & Edge Deployment'),
          ('output_5_sentinel_brief','6','Post-Publish Sentinel Brief')]
    for key,no,title in secs:
        sec=blueprint.get(key)
        story.append(Paragraph('%s. %s'%(no,title),styles['TOCHeading1']))
        story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
        _section_banner(story,styles,no,title)
        if sec:
            _add_content(story,sec,styles,width=usable_width)
        else:
            story.append(Paragraph('<i>No data produced for this section.</i>',styles['note']))
        story.append(PageBreak())

    # ---- 7. Module Results ----
    story.append(Paragraph('7. Module Results (M01 - M22)',styles['TOCHeading1']))
    story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
    _section_banner(story,styles,'7','Module Results (M01 - M22)')
    story.append(Spacer(1,6))
    first_module=True
    for i in range(1,23):
        k='M%02d'%i
        mr=module_results.get(k)
        if not mr: continue
        if first_module:
            first_module=False
        else:
            story.append(PageBreak())
        hdr=Table([[Paragraph('<font color="#ffffff">MODULE %d</font>'%i,ParagraphStyle('n',fontName=_F(True),fontSize=8,textColor=HexColor('#ffffff'))),
                    Paragraph('<font color="#ffffff">%s</font>'%_esc_pdf(_MODULE_NAMES.get(k,k)),ParagraphStyle('t2',fontName=_F(True),fontSize=12,leading=16,textColor=HexColor('#ffffff')))]],
                   colWidths=[usable_width*0.18,usable_width*0.82],hAlign='LEFT')
        hdr.setStyle(TableStyle([('BACKGROUND',(0,0),(0,0),_BRAND_DARK),
                                 ('BACKGROUND',(1,0),(1,0),_BRAND),
                                 ('VALIGN',(0,0),(-1,-1),'MIDDLE'),
                                 ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
                                 ('LEFTPADDING',(0,0),(0,0),0),('LEFTPADDING',(1,0),(1,0),10),
                                 ('RIGHTPADDING',(0,0),(-1,-1),10),
                                 ('BOX',(0,0),(-1,-1),0.5,_BRAND_DARK)]))
        story.append(hdr)
        story.append(Spacer(1,4))
        if isinstance(mr,dict) and mr.get('error'):
            story.append(Paragraph('<font color="#dc2626"><b>Error:</b> %s</font>'%_esc_pdf(mr['error']),styles['body']))
        else:
            _add_content(story,mr,styles,depth=0,width=usable_width)
        if isinstance(mr,dict):
            sb=mr.get('score_benchmarks') or []
            if sb:
                story.append(Paragraph('Score Benchmarks - what to aim for',styles['h3']))
                rows=[{'Score':b.get('key',''),'Your Value':b.get('value'),'Target':_bench_target(b),'Level':str(b.get('level','')).upper(),'Rankings':b.get('rankings',''),'AI Overview':b.get('ai_overview',''),'AI Citations':b.get('ai_citation','')} for b in sb[:12]]
                _add_table(story,rows,styles,usable_width,maxrows=12)
                story.append(Paragraph('Benchmarks are standard industry guidance (heuristic, unverified), not measured ranking guarantees.',styles['note']))
            pb=mr.get('recommendation_playbook') or {}
            if pb:
                story.append(Paragraph('Recommendations & Action Plan (after analysis)',styles['h3']))
                story.append(Paragraph('<b>What To Do</b>',styles['h4']))
                for w in (pb.get('what_to_do') or []):
                    story.append(Paragraph('&#8226; '+_txt(w),styles['body']))
                story.append(Paragraph('<b>When To Do It</b>',styles['h4']))
                for w in (pb.get('when_to_do') or []):
                    story.append(Paragraph('&#8226; '+_txt(w),styles['body']))
                tools=pb.get('tools_to_use') or []
                if tools:
                    story.append(Paragraph('<b>Tools To Use</b>',styles['h4']))
                    _add_table(story,[{'Tool':t.get('tool',''),'How To Use':t.get('use','')} for t in tools],styles,usable_width)
                ab=pb.get('ab_test_plan') or {}
                if ab:
                    story.append(Paragraph('<b>A/B Test Plan - how to verify it works</b>',styles['h4']))
                    _add_kv(story,styles,[
                        ('Hypothesis',ab.get('hypothesis','')),('Variant A',ab.get('variant_a','')),
                        ('Variant B',ab.get('variant_b','')),('Metrics',', '.join(ab.get('metrics',[]) or [])),
                        ('Duration (days)',ab.get('duration_days','')),('How To Judge',ab.get('check',''))],usable_width)
        if isinstance(mr,dict):
            lvs=mr.get('live_verified_statistics') or {}
            if lvs.get('statistics'):
                story.append(Paragraph('Live Verified Statistics (real, sourced)',styles['h3']))
                _add_table(story,[{'#':i+1,'Statistic':s.get('stat',''),'Source':s.get('source_title','') or s.get('source_url','')} for i,s in enumerate(lvs['statistics'][:10])],styles,usable_width)

    # ---- 8. Shared intelligence context (one copy, referenced by modules) ----
    intel = results.get('intelligence_context') or {}
    if intel:
        story.append(PageBreak())
        story.append(Paragraph('8. Intelligence Context',styles['TOCHeading1']))
        story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
        _section_banner(story,styles,'8','Intelligence Context (shared, not duplicated)')
        view = {k: v for k, v in intel.items()
                if k not in ('competitive_benchmark', 'research')}
        view['research'] = {
            'verification': intel.get('research_verification', {}),
            'claims': [{'id': c.get('id'), 'claim': c.get('claim'),
                        'tag': c.get('tag'), 'source_url': c.get('source_url'),
                        'caveats': c.get('caveats')}
                       for c in (intel.get('research') or {}).get('claims', [])],
        }
        _add_content(story,view,styles,width=usable_width)

    # ---- 9. Appendix (skipped in narrative-only slim mode) ----
    if narrative_only:
        story.append(Paragraph('9. Full Data Appendix (slim mode)',styles['TOCHeading1']))
        story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
        story.append(Paragraph('Slim narrative PDF: full JSON available via /api/download_json or the Raw JSON tab (downloadable artifact).',styles['body']))
        story.append(Spacer(1,6))
    else:
        story.append(Paragraph('9. Full Data Appendix',styles['TOCHeading1']))
        story.append(HRFlowable(width='100%',thickness=0.8,color=_BRAND,spaceBefore=1,spaceAfter=8))
        _section_banner(story,styles,'9','Full Data Appendix')
        story.append(Paragraph('Complete raw data used to generate this report (programmatic use). For large reports prefer /api/download_json.',styles['body']))
        story.append(Spacer(1,6))
        export={k:v for k,v in results.items() if k!='_url_data'}
        if url_data:
            export['_url_data']={k:v for k,v in url_data.items() if k not in ('raw_html','page_text')}
        try:
            raw=json.dumps(export,ensure_ascii=False,indent=1,default=str)
        except Exception:
            raw=str(export)
        if len(raw)>200000:
            raw=raw[:200000]+'\n... [truncated — download full JSON via /api/download_json]'
        _add_raw_json(story,styles,raw)
    doc.multiBuild(story,onFirstPage=_first_page,onLaterPages=_pdf_footer)
    buf.seek(0)
    return buf.read()

