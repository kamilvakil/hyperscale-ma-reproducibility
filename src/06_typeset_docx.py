# Optional. Typeset the manuscript markdown as a Nature-style Word file: python src/06_typeset_docx.py manuscript.md out.docx
"""Typeset manuscript.md as a Nature Portfolio Matters Arising Word file: superscript numbered citations in order of first
appearance, Nature reference style, real sub/superscripts, double spacing, continuous line numbers, figure legends after refs."""
import re,sys
from docx import Document
from docx.shared import Pt,Cm
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
SRC=sys.argv[1]; OUT=sys.argv[2]
REF={
'guidi2026assessing':"Guidi, G. et al. Assessing the carbon emissions and energy consumption of US hyperscale data centres. *Nat. Sustain.* https://doi.org/10.1038/s41893-026-01985-7 (2026).",
'miller2023evaluating':"Miller, G. J., Pease, G., Shi, W. & Jenn, A. Evaluating the hourly emissions intensity of the US electricity system. *Environ. Res. Lett.* **18**, 044020 (2023).",
'energy2025open':"Miller, G. J., Rouille d'Orfeuil, B. & Shi, W. Open Grid Emissions Dataset 2005–2025 (early release), v0.8.0. Zenodo https://doi.org/10.5281/zenodo.22052851 (2026).",
'chalendar2019tracking':"de Chalendar, J. A., Taggart, J. & Benson, S. M. Tracking emissions in the US electricity system. *Proc. Natl Acad. Sci. USA* **116**, 25497–25502 (2019).",
'silerevans2012marginal':"Siler-Evans, K., Azevedo, I. L. & Morgan, M. G. Marginal emissions factors for the U.S. electricity system. *Environ. Sci. Technol.* **46**, 4742–4748 (2012).",
'callaway2017location':"Callaway, D. S., Fowlie, M. & McCormick, G. Location, location, location: the variable value of renewable energy and demand-side efficiency resources. *J. Assoc. Environ. Resour. Econ.* **5**, 39–75 (2018).",
'gagnon2025cambium':"Gagnon, P. et al. *Cambium 2024 Scenario Descriptions and Documentation* NREL/TP-6A40-93005 https://doi.org/10.2172/2558937 (National Renewable Energy Laboratory, 2025).",
'gagnon2022planning':"Gagnon, P. & Cole, W. Planning for the evolution of the electric grid with a long-run marginal emission rate. *iScience* **25**, 103915 (2022).",
'siddik2021environmental':"Siddik, M. A. B., Shehabi, A. & Marston, L. The environmental footprint of data centers in the United States. *Environ. Res. Lett.* **16**, 064017 (2021).",
'holland2022why':"Holland, S. P., Kotchen, M. J., Mansur, E. T. & Yates, A. J. Why marginal CO~2~ emissions are not decreasing for US electricity: estimates and implications for climate policy. *Proc. Natl Acad. Sci. USA* **119**, e2116632119 (2022).",
'protocol2025electricity':"Greenhouse Gas Protocol. *Electricity-Sector Consequential Accounting: Public Consultation* (opened 20 October 2025) https://ghgprotocol.org/ghg-protocol-public-consultations (World Resources Institute & World Business Council for Sustainable Development, 2025).",
'brander2022most':"Brander, M. The most important GHG accounting concept you may not have heard of: the attributional-consequential distinction. *Carbon Manag.* **13**, 337–339 (2022).",
'agency2024avert':"US Environmental Protection Agency. AVERT Avoided Emission Rates 2017–2023, v4.3 https://www.epa.gov/avert/avoided-emission-rates-generated-avert (US EPA, 2024).",
'agency2025emissions':"US Environmental Protection Agency. *The Emissions & Generation Resource Integrated Database: eGRID Technical Guide with Year 2023 Data* https://www.epa.gov/system/files/documents/2025-01/egrid2023_technical_guide.pdf (US EPA, 2025).",
'miller2022hourly':"Miller, G. J., Novan, K. & Jenn, A. Hourly accounting of carbon emissions from electricity consumption. *Environ. Res. Lett.* **17**, 044073 (2022).",
}
md=open(SRC).read().split('---',2)[2]
order=[]
def cite(m):
    keys=[k.strip().lstrip('@') for k in m.group(1).split(';')]
    nums=[]
    for k in keys:
        if k not in order: order.append(k)
        nums.append(order.index(k)+1)
    nums=sorted(nums); out=[];i=0
    while i<len(nums):
        j=i
        while j+1<len(nums) and nums[j+1]==nums[j]+1: j+=1
        out.append(f"{nums[i]}–{nums[j]}" if j-i>=2 else ",".join(map(str,nums[i:j+1]))); i=j+1
    return "<<SUP:"+",".join(out)+">>"
md=re.sub(r'\s?\[(@[^\]]+)\]',cite,md)
md=md.replace('## References','').rstrip()
doc=Document(); st=doc.styles['Normal']; st.font.name='Arial'; st.font.size=Pt(11)
st.element.rPr.rFonts.set(qn('w:eastAsia'),'Arial')
pf=st.paragraph_format; pf.line_spacing_rule=WD_LINE_SPACING.DOUBLE; pf.space_after=Pt(0)
sec=doc.sections[0]
for s in ('left_margin','right_margin','top_margin','bottom_margin'): setattr(sec,s,Cm(2.5))
ln=OxmlElement('w:lnNumType'); ln.set(qn('w:countBy'),'1'); ln.set(qn('w:restart'),'continuous'); sec._sectPr.append(ln)
TOK=re.compile(r'(<<SUP:[^>]+>>|\*\*[^*]+\*\*|\*[^*]+\*|~[^~]+~|\^[^^]+\^)')
def add_runs(p,text,bold=False):
    for part in TOK.split(text):
        if not part: continue
        if part.startswith('<<SUP:'): r=p.add_run(part[6:-2]); r.font.superscript=True
        elif part.startswith('**'): add_runs(p,part[2:-2],True); continue
        elif part.startswith('*'): r=p.add_run(part[1:-1]); r.italic=True
        elif part.startswith('~'): r=p.add_run(part[1:-1]); r.font.subscript=True
        elif part.startswith('^'): r=p.add_run(part[1:-1]); r.font.superscript=True
        else: r=p.add_run(part)
        if bold: r.bold=True
blocks=[b.strip() for b in md.split('\n\n') if b.strip()]
legends=[b for b in blocks if b.startswith('**Fig.')]; body=[b for b in blocks if not b.startswith('**Fig.')]
for b in body:
    if b.startswith('# '): p=doc.add_paragraph(); r=p.add_run(b[2:]); r.bold=True; r.font.size=Pt(14); continue
    if b.startswith('## '): p=doc.add_paragraph(); r=p.add_run(b[3:]); r.bold=True; continue
    add_runs(doc.add_paragraph(),b)
p=doc.add_paragraph(); r=p.add_run('References'); r.bold=True
for i,k in enumerate(order,1): add_runs(doc.add_paragraph(),f"{i}. {REF[k]}")
for L in legends: add_runs(doc.add_paragraph(),L)
doc.save(OUT); print('refs',len(order),order)
