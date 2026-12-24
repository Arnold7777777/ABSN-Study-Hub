"""Shared adult ACLS comparison for the rhythm and pharmacology study guides."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ART = "assets/rhythm-atlas-2026/four-cardiac-medications.png"
CSS = "assets/rhythm-atlas-2026/cardiac-meds.css"
TITLE = "Adenosine, epinephrine, amiodarone and lidocaine"
JUMP = 'lecture-03.html#cardiac-meds'


def handout(page, name, prefix):
    # Use each topic's original handout, rather than maintaining a separate ID list.
    source = (ROOT / page).read_text(encoding="utf-8")
    src = re.search(r'<img src="\.\./(assets/simple-nursing/previews/[^"]+)"', source)[1]
    pdf = re.search(r'class="snsrcl" href="([^"]+)"', source)[1]
    return f'''<figure>
<a href="{prefix}{src}" target="_blank" rel="noopener"><img src="{prefix}{src}" width="1400" height="1980" loading="lazy" decoding="async" alt="Simple Nursing original handout on {name}"></a>
<figcaption>Simple Nursing original · {name}<br><a href="{prefix}{src}" target="_blank" rel="noopener">Full-size handout</a> · <a href="{pdf}" target="_blank" rel="noopener">Original PDF</a></figcaption>
</figure>'''


def guide(prefix="../", existing_handout=False):
    comparison = f'''<figure>
<a href="{prefix}{ART}" target="_blank" rel="noopener"><img src="{prefix}{ART}" width="1024" height="1536" loading="lazy" decoding="async" alt="Four memory pictures. Adenosine pauses conduction through the AV node. Epinephrine constricts vessels during CPR. For persistent ventricular fibrillation or pulseless ventricular tachycardia after shocks, consider amiodarone or lidocaine."></a>
<figcaption>Study Hub original · Four cardiac medications<br><a href="{prefix}{ART}" target="_blank" rel="noopener">Open full-size picture</a></figcaption>
</figure>'''
    if not existing_handout:
        comparison += handout("cardio/NG-094_adenosine.html", "Adenosine", prefix)
    return f'''<section id="cardiac-meds" aria-labelledby="cardiac-meds-title" data-absn-keep>
<h2 id="cardiac-meds-title">Four cardiac medications · Does the patient have a pulse?</h2>
<div class="cm-pictures">{comparison}</div>
<ul>
<li><strong>Adenosine · pause.</strong> For stable, regular, narrow-complex supraventricular tachycardia (SVT), try vagal maneuvers first. Adenosine briefly blocks conduction through the atrioventricular (AV) node. Monitor the rhythm. Follow a rapid IV push immediately with a saline flush.</li>
<li><strong>Epinephrine · squeeze.</strong> During cardiac arrest, it narrows blood vessels to help blood reach the heart and brain during compressions. Give promptly for pulseless electrical activity (PEA) or asystole. For ventricular fibrillation (VF) or pulseless ventricular tachycardia (VT), shock first.</li>
<li><strong>Amiodarone · conductor.</strong> Slows abnormal electrical activity in the ventricles. Think persistent VF or pulseless VT after shocks. An infusion is also an option for stable monomorphic VT with a pulse.</li>
<li><strong>Lidocaine · lid on sparks.</strong> Blocks sodium channels to suppress abnormal ventricular impulses. In cardiac arrest, it is an alternative to amiodarone for VF or pulseless VT that persists despite shocks.</li>
</ul>
<p class="cm-alert"><strong>Adult cardiac arrest:</strong> Start CPR and attach a defibrillator. Shock VF or pulseless VT. For persistent VF or pulseless VT, the adult algorithm gives epinephrine during CPR after shock 2 and considers <strong>amiodarone OR lidocaine</strong> during CPR after shock 3. PEA and asystole are nonshockable.</p>
<details><summary>What if the patient has a pulse but is unstable?</summary>
<ul><li>When a tachyarrhythmia causes hypotension, new confusion, shock, ischemic chest discomfort or acute heart failure, prepare for prompt synchronized cardioversion for SVT or monomorphic VT.</li>
<li>Sustained polymorphic VT requires immediate unsynchronized shock. Avoid adenosine for irregular or polymorphic wide-complex rhythms.</li></ul>
</details>
<nav class="cm-reading" aria-label="Four cardiac medication references">
<a href="{prefix}essentials/NG-062_antidysrhythmics-4.html#fig-19r0eqxjszjubb-klzthgnzjbnnezj1kf">Lidocaine and amiodarone handout &amp; notes</a>
<a href="https://cpr.heart.org/en/-/media/CPR-Files/CPR-Guidelines-Files/2025-Algorithms/Algorithm-ACLS-CA-250527.pdf">AHA · Adult cardiac arrest</a>
<a href="https://cpr.heart.org/en/-/media/CPR-Files/CPR-Guidelines-Files/2025-Algorithms/Algorithm-ACLS-Tachycardia-250514.pdf">AHA · Tachycardia with a pulse</a>
</nav>
</section>'''
