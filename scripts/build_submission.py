#!/usr/bin/env python3
"""Build the searchable combined PDF and nine-slide PPTX pack."""
import csv, pathlib, os, subprocess

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF_OUT = ROOT / 'S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pdf'
PPT_OUT = ROOT / 'S5CSPE04_ABL2_1SI24CS157_Satyakam_Vats.pptx'

def read_csv(path):
    return list(csv.DictReader(path.open(encoding='utf-8'))) if path.exists() else []

def build_pdf():
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
    summary = read_csv(ROOT / 'results' / 'summary.csv')
    storage = read_csv(ROOT / 'results' / 'storage.csv')
    styles = getSampleStyleSheet()
    body = ParagraphStyle('Body', parent=styles['Normal'], fontName='Times-Roman', fontSize=10.5, leading=13, spaceAfter=5)
    small = ParagraphStyle('Small', parent=body, fontSize=8.5, leading=10)
    heading = ParagraphStyle('Heading', parent=styles['Heading2'], fontName='Times-Bold', fontSize=12, leading=14, spaceBefore=7, spaceAfter=4)
    title = ParagraphStyle('Title2', parent=styles['Title'], fontName='Times-Bold', fontSize=18, leading=22, alignment=TA_CENTER)
    center = ParagraphStyle('Center', parent=body, alignment=TA_CENTER)
    story = []
    def P(text, style=body):
        story.append(Paragraph(str(text).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('\n','<br/>'), style))
    def H(text): story.append(Paragraph(text, heading))
    def table(data, widths, fontsize=8):
        t = Table(data, colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('FONTNAME',(0,0),(-1,0),'Times-Bold'), ('FONTNAME',(0,1),(-1,-1),'Times-Roman'),
            ('FONTSIZE',(0,0),(-1,-1),fontsize), ('LEADING',(0,0),(-1,-1),fontsize+2),
            ('GRID',(0,0),(-1,-1),0.35,colors.grey), ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d9e2f3')),
            ('VALIGN',(0,0),(-1,-1),'TOP'), ('LEFTPADDING',(0,0),(-1,-1),4), ('RIGHTPADDING',(0,0),(-1,-1),4)]))
        story.extend([t, Spacer(1,5)])
    story.extend([Spacer(1,35*mm), Paragraph('SIDDAGANGA INSTITUTE OF TECHNOLOGY, TUMAKURU-572103',center), Spacer(1,8), Paragraph('Activity Based Learning 2',title), Spacer(1,8), Paragraph('Research Project Report on',center), Paragraph('Prefetch-aware LLC replacement with modern L1D and L2 prefetchers',title), Spacer(1,12), Paragraph('Course: S5CSPE04, V Semester CSE, Odd Semester 2026-27',center), Paragraph('Faculty: Dr. Kallinatha H D',center), Spacer(1,14), Paragraph('Student: Satyakam Vats',center), Paragraph('USN: 1SI24CS157',center), Paragraph('Project: P09',center), Spacer(1,20), Paragraph('Marks, evaluator, signature, remarks and faculty-verification fields are intentionally blank.',center), PageBreak()])
    H('Table of contents')
    table([['Section','Page'],['1. Introduction, problem, objectives and work plan','_____'],['2. Literature review and gap','_____'],['3. Method and setup','_____'],['4. Results','_____'],['5. Discussion and threats to validity','_____'],['6. Conclusion and future work','_____'],['7. GitHub and reproduction','_____'],['8. Learning log and CO-PO-PSO mapping','_____'],['9. Submission pack and verification','_____']], [125*mm,25*mm])
    story.append(PageBreak())
    H('1. Introduction, problem, objectives and work plan')
    P('Hardware prefetchers can reduce demand miss latency, but their fills also compete for finite LLC ways. A replacement policy that treats every fill identically may keep an inaccurate prefetch and evict a line that the core will reuse. P09 studies this interaction in the DPC4 ChampSim environment with Berti at L1D and Pythia at L2, after those facts are verified from the pinned checkout.')
    P('The objectives are to reproduce the DPC4 baseline on a fixed trace subset; compare the verified baseline policy with LRU, SRRIP, SHiP-PC, PACMan-M, PACMan-H and PACMan-HM; count prefetch fills and useless-prefetch evictions; report demand LLC MPKI and IPC speedup; and compute the added-state cost of every policy.')
    P('The 24-hour human work plan follows the project sheet: planning 2 hours; setup and baseline 5; reading and gap statement 4; experiments 7; analysis 2; repository, report and PPT 3; and evidence check 1. Machine simulation time is outside that total. Dates and signatures remain blank for the student.')
    H('2. Literature review and revised gap')
    P('PACMan motivates request-type-aware insertion and promotion on an RRIP substrate. RRIP supplies the low-state control. SHiP supplies signature-based reuse prediction. Hawkeye and the Belady-mimic paper explain why reuse prediction can outperform fixed recency, while Berti supplies the modern L1D prefetch context. The literature check also identified newer related work, so the gap is not stated as no prefetch-aware replacement exists.')
    P('The revised question is narrower and reproducible: on a fixed DPC4 commit, how do low-state replacement policies interact with Berti and Pythia across AI-ML, Graph, Google and SPEC17, under FullBW and LimitBW, when performance and every added state bit are reported together? The complete table and sources are in docs/literature_table.md.')
    H('3. Method and setup')
    P('Trace selection is fixed before results: paths are read from manifest.txt, hashed with the committed P09-trace-split-v1 rule, sorted independently within four collections, and split into five training and three held-out traces per collection. No result file is read by the selector. The actual manifest hash and selected rows must be recorded before the first simulator run.')
    P('The main matrix is two single-core bandwidth configurations, seven policies and the selected traces. The optional 4-core run and SHiP++-style extension are excluded from the core claim. Policy modules use the class-based replacement interface documented by ChampSim, but the actual fork must be compiled and checked before the student treats the code as verified.')
    P('A prefetch bit is tracked for each LLC line. A fill is prefetch-originated only when the observed LLC fill request has access_type PREFETCH. A later demand hit marks it useful. An eviction before such a demand hit is a useless-prefetch eviction. WRITE is treated as a writeback, not a demand use or a promotion. A counter-based test is required because request-type propagation is fork-specific.')
    H('Experiment matrix and metric definitions')
    P('The baseline policy is measured once per trace and configuration and is the denominator for every policy ratio. The comparison policy is run on the same trace, configuration, warm-up and simulation window. Training rows may guide insertion or promotion choices; held-out rows are reported without retuning. The no-prefetch control is a sanity check and is not a hidden tuning source.')
    P('Demand LLC MPKI is demand misses per thousand demand accesses. Prefetch-fill count is the number of LLC fills observed with PREFETCH type. Useless-prefetch evictions count prefetch-originated lines that leave before a later demand hit. Each metric remains blank when the raw output does not expose the required counter. The parser marks such a row partial rather than treating missing data as zero.')
    P('Storage is reported in logical hardware bits and in the simulator representation separately. The LLC budget comparison uses 256 KB of data capacity and 64-byte lines. The prefetch marker, predictor tables, RRPV or recency state, signatures and instrumentation are shown explicitly so that a low state cost cannot be claimed by hiding measurement overhead.')
    story.append(PageBreak())
    H('4. Results')
    if not summary:
        P('PENDING REAL RUNS: no raw ChampSim output or measured result CSV is present in this checkout. Consequently this report contains no invented IPC, MPKI, speedup, confidence interval, trace count or prefetch counter. Run the parser and bootstrap scripts after the pinned campaign; this section will then be regenerated from the CSVs.')
    else:
        P(f'Measured summary groups present: {len(summary)}. The table below is generated from results/summary.csv; trace counts and confidence intervals are not typed into the report.')
        data=[['Policy','Config','Suite','Split','n','GMean','CI low','CI high']]
        for r in summary[:24]: data.append([r.get('policy',''),r.get('config',''),r.get('suite',''),r.get('split',''),r.get('trace_count',''),r.get('geomean_speedup',''),r.get('ci95_low',''),r.get('ci95_high','')])
        table(data,[24*mm,22*mm,22*mm,18*mm,12*mm,19*mm,19*mm,19*mm],7)
    P('Figure 1. Geometric-mean speedup status for the fixed trace split; the generated SVG is figures/figure_1_results_status.svg. The caption names the plotted population and the script that produced it.')
    if storage:
        data=[['Policy','Added bytes','Budget fraction','State basis']]
        for r in storage: data.append([r['policy'],r['total_added_bytes'],r['budget_fraction'],r['notes']])
        table(data,[25*mm,25*mm,28*mm,95*mm],7)
    P('Table 1. Storage accounting generated from results/storage.csv for the declared 256 KB LLC and 64-byte lines. Instrumentation bits are shown separately in the CSV; they must not be silently presented as free hardware state.')
    story.append(PageBreak())
    H('5. Discussion and threats to validity')
    P('The central validity risk is provenance: the LLC may see propagated prefetches, writebacks and demand requests through different paths. The module therefore records the observed access type and requires a non-zero, plausible counter check. If the pinned fork does not preserve origin, the report must downgrade the usefulness result rather than infer it from a simulator-only future view.')
    P('Other threats are the pilot sample size, trace-domain representativeness, possible API differences between ChampSim versions, and parameter tuning. Training-only tuning and held-out reporting reduce overfitting but do not prove generalisation. Bootstrap intervals quantify sampling uncertainty, not simulator-model uncertainty. Results from the papers are context, not replacement for the measured DPC4 run.')
    H('6. Conclusion and future work')
    P('This project delivers a controlled implementation and a reproducible measurement plan. The current artifact is intentionally pending on the empirical campaign because the preparation host lacks storage, network and a usable C++ build path. Once runs are available, the student should report positive, negative or inconclusive findings with the same trace split and storage accounting.')
    P('Future work can examine 4-core interference, LLC prefetching, inclusive-cache back-invalidations, a separate SHCT for demand and prefetch lines, or a direct comparison with newer prefetch-aware policies. Each extension requires a new provenance and budget check.')
    H('7. GitHub and reproduction')
    P('The repository contains a MIT license, configuration metadata, source modules, raw-output and derived-result conventions, and one-command generators. Run reproduce.sh only after raw outputs exist; it rebuilds statistics, figures, PDF and PPTX without running a hidden campaign. The student must pin the final repository and create the abl2-submission tag after review.')
    H('8. Learning log and CO-PO-PSO mapping')
    P('The learning log has blank dates, hours and signatures. Proposed mapping: CO2 is evidenced by cache-state and MPKI analysis; CO3 by IPC and pipeline performance; PO1/PO2 by architecture reasoning and data analysis; PO3/PO4 by policy design and controlled experiments; PO5 by ChampSim, scripts and version control; PO10/PO11 by the report, talk and paper reading; PSO1 by the working system artifact. Page references are intentionally left for final pagination.')
    H('9. Submission and AI-assistance declaration')
    P('AI assistance was used to scaffold and review code, documentation and document-generation templates. The student must review every line, run the actual experiment, rewrite the handwritten notes in personal wording, and explain the code and results in the viva. Marks, evaluator and faculty-verification fields remain blank.')
    H('References')
    for r in ['Wu et al., PACMan, MICRO 2011, doi:10.1145/2155620.2155672.','Jaleel et al., RRIP, ISCA 2010, doi:10.1145/1815961.1815971.','Wu et al., SHiP, MICRO 2011, doi:10.1145/2155620.2155671.','Jain and Lin, Hawkeye, ISCA 2016, doi:10.1109/ISCA.2016.17.','Shah, Jain and Lin, Effective Mimicry of Belady’s MIN Policy, HPCA 2022, doi:10.1109/HPCA53966.2022.00048.','Navarro-Torres et al., Berti, MICRO 2022, doi:10.1109/MICRO56248.2022.00072.','Mostofi et al., PACIPV, ISCA 2025, doi:10.1145/3695053.3730993.','IP-CaT, ISCA 2026, arXiv:2605.12433.']:
        P(r, small)
    story.append(PageBreak())
    H('Handwritten reading notes draft')
    P('The following is a draft only. The student must rewrite it by hand; the editable source is docs/NOTES_TO_HANDWRITE.md. It covers PACMan, RRIP, SHiP, Belady-inspired replacement, Berti, Pythia, storage accounting, trace splitting and the revised gap. It is not evidence of handwriting.')
    story.append(PageBreak())
    H('Individual learning log')
    table([['Date','Activity / topic','Start-End','Hours','Evidence','Sign']]+[['','','','','','']]*10+[['Total','','','24','','']], [24*mm,58*mm,28*mm,16*mm,45*mm,22*mm],7)
    story.append(PageBreak())
    H('PPT handout and speaker-note prompts')
    for i,t in enumerate(['Problem and motivation','Gap and question','Method and trace split','Configurations and policies','Baseline verification','Main result','Analysis and storage','Threats and limits','Conclusion'],1):
        P(f'Slide {i}: {t}. Speaker prompt: explain the design choice, cite the actual artifact, and never state a value that is not in the generated CSV.', small)
    story.append(PageBreak())
    H('Faculty verification and student checklist')
    table([['Verification item','Verified','Faculty note / reference'],['Identity and USN match','',''],['Project ID and trace subset agree','',''],['Build log, commit and baseline checked','',''],['Literature table and notes checked','',''],['Repository sample rerun','',''],['24-hour log checked','',''],['Hard copy and soft copy complete','',''],['PPT and CO-PO-PSO checked','',''],['Viva completed','','']], [78*mm,30*mm,75*mm],7)
    for item in ['Front page completed; marks and evaluator fields blank.','Contents and page references filled after final pagination.','Commit, trace list, configs and raw outputs agree.','Six or more papers read and notes rewritten by hand.','CIs, trace counts and limitations reported.','Repository public or shared with exact commands.','PDF searchable, PPT readable and fonts checked.']:
        P('[ ] '+item,small)
    def footer(canvas, doc):
        canvas.saveState(); canvas.setFont('Times-Roman',8); canvas.drawCentredString(A4[0]/2,12*mm,f'P09 ABL2 | page {doc.page}'); canvas.restoreState()
    SimpleDocTemplate(str(PDF_OUT),pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=16*mm,bottomMargin=18*mm,title='P09 ABL2 submission pack',author='Satyakam Vats').build(story,onFirstPage=footer,onLaterPages=footer)

if __name__=='__main__':
    build_pdf()
    bundled_node = pathlib.Path(r'C:\Program Files\WindowsApps\OpenAI.CodexPrimaryRuntime.v26-1208-852-0_26.1208.852.0_x64__3k8sg7r9htsxt\dependencies\node\bin\node.exe')
    runtime_node = os.environ.get('RUNTIME_NODE', str(bundled_node) if bundled_node.exists() else 'node')
    subprocess.run([runtime_node, str(ROOT / 'scripts' / 'build_ppt.mjs')], check=True)
    print(PDF_OUT); print(PPT_OUT)
