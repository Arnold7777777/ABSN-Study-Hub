from html import escape
from pathlib import Path

from clinical_abbreviations import expand_card
from maternal_final_review import START as GUIDE_START, END as GUIDE_END, maternal_final_review

ROOT=Path(__file__).resolve().parents[1]
CANVAS='https://joyce.instructure.com/courses/90774/files/'
PEARLS=[
 ('Reproductive life planning and contraception',[
  'Diaphragm teaching, use and contraindications, including toxic shock history and uterine prolapse.',
  'Combined oral contraceptives, their mechanism and screening for smoking, hypertension and thrombosis.',
  'Ovulation tracking and fertility awareness. Emergency contraception pills and the copper IUD.']),
 ('Pregnancy assessment and calculations',[
  'Use Nägele’s rule to calculate an estimated due date.',
  'Sort presumptive, probable and positive signs of pregnancy.',
  'Practice GTPAL. Count gravida, term, preterm, abortions and living children.']),
 ('Placenta and fetal wellbeing',[
  'Review placental hCG, estrogen and progesterone production, nutrient transfer and waste removal.',
  'Practice identifying a reactive NST and review follow-up for a nonreactive result.',
  'Compare the fetal scalp electrode and intrauterine pressure catheter.']),
 ('Perinatal testing and amniotic fluid',[
  'Review indications for amniocentesis, L/S ratio as a lung-maturity concept and Rh immune globulin considerations.',
  'Buhler’s review lists 800–1,200 mL and straw-colored fluid as the course reference.',
  'Connect meconium-stained fluid with newborn assessment and aspiration risk.']),
 ('Labor and delivery',[
  'Practice the stages of labor, including latent, active and transition phases, birth and recovery.',
  'Review epidural preparation, sacral counterpressure and effleurage.',
  'Practice Leopold maneuvers and the implications of occiput posterior position.']),
 ('Nutrition and breastfeeding',[
  'Buhler’s review lists about 300 extra calories per day as a study cue. Review trimester-specific energy needs, foods to avoid and weight gain by prepregnancy BMI.',
  'Review breastfeeding benefits, including IgA, lactoferrin, lysozyme, bonding and uterine involution.',
  'Recognize mastitis and review prevention and management.']),
 ('Pregnancy complications',[
  'Review gestational diabetes risks, management and exercise guidance.',
  'Compare gestational hypertension, preeclampsia, eclampsia and HELLP syndrome.',
  'Compare placenta previa and abruption. Review hydatidiform mole, ectopic pregnancy and subinvolution.']),
 ('Postpartum care',[
  'Know expected lochia rubra, serosa and alba characteristics and timing.',
  'Recognize uterine atony and retained fragments as hemorrhage risks.',
  'Match oxytocin, misoprostol, methotrexate, magnesium sulfate and Rh immune globulin to their indications.']),
 ('Newborn care',[
  'Practice Moro, rooting, Babinski and tonic neck reflexes.',
  'Review fontanelles, molding, caput succedaneum and cephalohematoma.',
  'Review respiratory distress, hypoglycemia, jaundice and phototherapy. Practice safe sleep teaching for SIDS prevention.']),
 ('Cardiac considerations in pregnancy',[
  'Recognize dyspnea, tachycardia, edema and jugular venous distention as heart failure assessment cues.',
  'Review how the course addresses rest, positioning and sodium restriction in the individualized care plan.']),
]
PEARL_VISUALS = [
    [
        ('Diaphragm safety', [('🛡️', 'Barrier', 'Covers the cervix'), ('🧴', 'Use', 'Pair with spermicide'), ('⚑', 'Screen', 'Toxic shock history or prolapse')]),
        ('Combined pill screening', [('💊', 'Mechanism', 'Suppresses ovulation'), ('▤', 'Check', 'Blood pressure and smoking history'), ('⚑', 'Review', 'Clot history')]),
        ('Fertility awareness and emergency options', [('🗓️', 'Track', 'Identify the fertile window'), ('💊', 'Emergency option', 'Emergency contraceptive pill'), ('◈', 'Emergency option', 'Copper IUD')]),
    ],
    [
        ('Nägele’s rule', [('🗓️', 'Start', 'First day of the last period'), ('−', 'Go back', 'Subtract 3 months'), ('+', 'Move forward', 'Add 7 days and adjust the year')], ['sn-nageles-rule-expected-date-of-birth']),
        ('Three types of pregnancy signs', [('◌', 'Presumptive', 'Patient reports missed periods'), ('◐', 'Probable', 'Positive pregnancy test'), ('●', 'Positive', 'Fetus seen on ultrasound')], ['sn-signs-of-pregnancy']),
        ('Count GTPAL', [('G', 'Gravida', 'Total pregnancies'), ('T', 'Term', 'Term pregnancies delivered'), ('P', 'Preterm', 'Preterm pregnancies delivered'), ('A', 'Abortions', 'Pregnancy losses or terminations before viability'), ('L', 'Living', 'Living children')]),
    ],
    [
        ('Jobs of the placenta', [('⚙', 'Makes hormones', 'hCG, estrogen and progesterone'), ('→', 'Toward fetus', 'Oxygen and nutrients'), ('←', 'Toward mother', 'Carbon dioxide and waste')]),
        ('Read the nonstress test', [('⌁', 'Reactive', 'Enough qualifying accelerations'), ('⌛', 'Nonreactive', 'Too few qualifying accelerations'), ('⚑', 'Next step', 'Review extended monitoring or further assessment')]),
        ('What the internal monitors measure', [('♥', 'Scalp electrode', 'Fetal heart rate'), ('▥', 'Pressure catheter', 'Contraction strength and resting tone')], ['external-vs-internal-fetal-monitor']),
    ],
    [
        ('Amniocentesis review', [('💧', 'Sample', 'Amniotic fluid'), ('🫁', 'L/S ratio', 'A lung maturity concept'), ('🛡️', 'After the procedure', 'Check Rh immune globulin indications')]),
        ('Amniotic fluid course reference', [('💧', 'Volume in Bühler’s review', '800–1,200 mL'), ('◒', 'Appearance in the review', 'Straw-colored')]),
        ('Meconium-stained fluid', [('◉', 'Cue', 'Meconium in the fluid'), ('🫁', 'Concern', 'Aspiration risk'), ('⚑', 'Assess', 'Newborn breathing and tone')]),
    ],
    [
        ('Four stages of labor', [('1', 'Dilation', 'Latent, active and transition'), ('2', 'Birth', 'Full dilation to newborn birth'), ('3', 'Placenta', 'Newborn birth to placental delivery'), ('4', 'Recovery', 'Assess tone, bleeding and vital signs')], ['1st-stage-labor','2nd-stage-of-labor','4th-stage-of-labor']),
        ('Three labor comfort options', [('▤', 'Epidural', 'Review preparation and monitoring'), ('🤚', 'Counterpressure', 'Steady pressure at the sacrum'), ('〰', 'Effleurage', 'Light rhythmic stroking')], ['labor-pain-control','epidural-nerve-block']),
        ('Leopold maneuvers and fetal position', [('🤚', 'Palpate', 'Find the fetal back and presenting part'), ('↶', 'Occiput posterior', 'Back of the fetal head faces the maternal back'), ('⚑', 'Link the cue', 'May contribute to back labor')]),
    ],
    [
        ('Nutrition during pregnancy', [('🍽️', 'Bühler’s cue', 'About 300 extra calories daily in the review'), ('🗓️', 'Energy needs', 'Review by trimester'), ('▤', 'Individualize', 'Check food safety and prepregnancy BMI')], ['nutrition-with-pregnancy']),
        ('Breastfeeding benefits', [('🛡️', 'Infant defenses', 'IgA, lactoferrin and lysozyme'), ('♥', 'Connection', 'Supports bonding'), ('↘', 'Uterine recovery', 'Supports involution')], ['steps-to-breastfeeding']),
        ('Recognize mastitis', [('◉', 'Breast cues', 'Tenderness, warmth and redness'), ('🌡️', 'Systemic cues', 'Fever or chills may occur'), ('⚑', 'Review', 'Prevention, assessment and management')], ['mastitis-uti-dvt']),
    ],
    [
        ('Gestational diabetes', [('▤', 'Recognize', 'Review risks and screening'), ('💧', 'Monitor', 'Track blood glucose as directed'), ('🍽️', 'Manage', 'Nutrition, activity and medication as indicated')], ['gestational-diabetes-2']),
        ('Sort hypertensive disorders', [('↑', 'Gestational hypertension', 'New hypertension after 20 weeks'), ('⚑', 'Preeclampsia', 'Proteinuria or qualifying organ findings'), ('⚡', 'Eclampsia', 'New seizures associated with preeclampsia'), ('▤', 'HELLP', 'Hemolysis, elevated liver enzymes, low platelets')], ['preeclampsia-hellp']),
        ('Separate five complication cues', [('◉', 'Previa', 'Placenta over or near the cervical opening'), ('↗', 'Abruption', 'Placenta separates before birth'), ('◌', 'Molar pregnancy', 'Abnormal trophoblastic growth'), ('↪', 'Ectopic', 'Implantation outside the uterine cavity'), ('⌛', 'Subinvolution', 'Delayed return of the uterus toward its pre-pregnancy size')], ['placenta-previa','placental-abruption','hydatidiform-mole-oligohydramnios','ectopic-pregnancy']),
    ],
    [
        ('Lochia changes over time', [('●', 'Rubra', 'Early and red'), ('◐', 'Serosa', 'Then pink or brown'), ('○', 'Alba', 'Later, pale or whitish')], ['lochia-assessment']),
        ('Two causes of postpartum hemorrhage', [('◒', 'Tone', 'Uterine atony feels boggy'), ('◈', 'Tissue', 'Retained fragments can interfere with contraction'), ('⚑', 'Act', 'Assess bleeding and uterine tone and get help for suspected hemorrhage')], ['postpartum-hemorrhage']),
        ('Match each medication to its role', [('💊', 'Oxytocin and misoprostol', 'Uterotonics used in obstetric care'), ('◎', 'Methotrexate', 'Treatment for selected ectopic pregnancies'), ('⚡', 'Magnesium sulfate', 'Seizure prevention or treatment in preeclampsia or eclampsia'), ('🛡️', 'Rh immune globulin', 'Prevents Rh sensitization when indicated')], ['mother-baby-pharmacology']),
    ],
    [
        ('Four newborn reflexes', [('↔', 'Moro', 'Arms extend then return'), ('↪', 'Rooting', 'Turns toward a stroked cheek'), ('↗', 'Babinski', 'Toes fan with sole stimulation'), ('⇆', 'Tonic neck', 'Fencing posture with head turned')]),
        ('Newborn head assessment', [('◇', 'Fontanelle', 'Soft space between skull bones'), ('↔', 'Molding', 'Skull bones can overlap after birth'), ('◉', 'Caput', 'Scalp swelling can cross sutures'), ('●', 'Cephalohematoma', 'Blood collection stays within suture lines')]),
        ('Newborn cues and safe sleep', [('🫁', 'Breathing', 'Grunting or retractions need assessment'), ('💧', 'Glucose', 'Jitteriness can signal hypoglycemia'), ('◉', 'Jaundice', 'Check bilirubin and review phototherapy'), ('☾', 'Safe sleep', 'Place baby on their back on a firm, flat sleep surface')], ['sids-neonatal-sepsis']),
    ],
    [
        ('Heart failure assessment cues', [('🫁', 'Breathing', 'Dyspnea'), ('♥', 'Pulse', 'Tachycardia'), ('💧', 'Fluid congestion', 'Edema and neck-vein distention')]),
        ('Individualize the cardiac care plan', [('☾', 'Rest', 'Plan rest with the care team'), ('↗', 'Position', 'Use positioning appropriate to symptoms'), ('▤', 'Sodium', 'Follow the individualized plan')]),
    ],
]

HANDOUTS = {'sn-nageles-rule-expected-date-of-birth': ('Nageles Rule (Expected Date of Birth)',
                                            'https://drive.google.com/file/d/1UFaajectJaEksSs208y8VZebICX1Zn8k/view',
                                            538,
                                            760),
 'sn-signs-of-pregnancy': ('Signs of Pregnancy',
                           'https://drive.google.com/file/d/1-pOZthLGBEA6AnqFfv4EzBWyxsUtJPk8/view',
                           538,
                           760),
 'external-vs-internal-fetal-monitor': ('External vs. Internal Fetal Monitor',
                                        'https://drive.google.com/file/d/1JhjLtQzfTYfPpt9TY6YmzvsYlyjKPSGU/view',
                                        538,
                                        760),
 '1st-stage-labor': ('1st Stage Labor',
                     'https://drive.google.com/file/d/1bd-6otw4RbTGhKvfa8m6LofyZu6lrdah/view',
                     538,
                     760),
 '2nd-stage-of-labor': ('2nd Stage of Labor',
                        'https://drive.google.com/file/d/1_Ew3ElNsMN8FEUsD9RVXjEWnQZRGsDAL/view',
                        538,
                        760),
 '4th-stage-of-labor': ('4th Stage of Labor',
                        'https://drive.google.com/file/d/16YjsnRS28oWkQjGPbW1otFI-N053Xhgk/view',
                        538,
                        760),
 'labor-pain-control': ('Labor Pain Control',
                        'https://drive.google.com/file/d/1tB83q035AlWL9DzBk6L-HuAVCnJmUtXp/view',
                        538,
                        760),
 'epidural-nerve-block': ('Epidural & Nerve Block',
                          'https://drive.google.com/file/d/1jmeEX7CjnB93iEUDnh9AbWNgPz5c8VBn/view',
                          538,
                          760),
 'nutrition-with-pregnancy': ('Nutrition with Pregnancy',
                              'https://drive.google.com/file/d/1Si8RHr1WFJG3sdCxqXseIxW4VvGhXgrI/view',
                              538,
                              760),
 'steps-to-breastfeeding': ('Steps to Breastfeeding',
                            'https://drive.google.com/file/d/1XAvGNATqFE2N0DaBxw8zstPmm-nbWNeL/view',
                            538,
                            760),
 'mastitis-uti-dvt': ('Mastitis, UTI, DVT',
                      'https://drive.google.com/file/d/1sBvSGlqCX3PEIwhzKwspRHrUhVTPyldv/view',
                      538,
                      760),
 'gestational-diabetes-2': ('Gestational Diabetes 2',
                            'https://drive.google.com/file/d/1SyrTkze9bq0pJ4Y5TOs0d1BasP2J6ATT/view',
                            538,
                            760),
 'preeclampsia-hellp': ('Preeclampsia & HELLP',
                        'https://drive.google.com/file/d/1aCoAHieW62PEb3NsDCsX4CCYABbuX-FO/view',
                        538,
                        760),
 'placenta-previa': ('Placenta Previa',
                     'https://drive.google.com/file/d/1KPexiYxQ0JLY0oPdAdKAnG6ub4CKIWsS/view',
                     538,
                     760),
 'placental-abruption': ('Placental Abruption',
                         'https://drive.google.com/file/d/1jbeP_28uLDUHYZS_pW6AyURA5PjKFAHL/view',
                         538,
                         760),
 'hydatidiform-mole-oligohydramnios': ('Hydatidiform Mole & Oligohydramnios',
                                       'https://drive.google.com/file/d/1lDxU0-yMW1MUzmparq7OYjCzvMu97uBG/view',
                                       538,
                                       760),
 'ectopic-pregnancy': ('Ectopic Pregnancy',
                       'https://drive.google.com/file/d/18_BCjdjqz9jZ97b7FrL1exXqtpkKZdzr/view',
                       538,
                       760),
 'lochia-assessment': ('Lochia Assessment',
                       'https://drive.google.com/file/d/1LdBn9C1x7etQen8SQnf52sJiWp91aZ5Y/view',
                       538,
                       760),
 'postpartum-hemorrhage': ('Postpartum Hemorrhage',
                           'https://drive.google.com/file/d/1uyersHDj0R-ZgplMuihADbcGDvFsuNJL/view',
                           538,
                           760),
 'mother-baby-pharmacology': ('Mother & Baby Pharmacology',
                              'https://drive.google.com/file/d/1mWKqzBsqvNXvc9nTgtlOVkVJb9LfnbUi/view',
                              538,
                              760),
 'sids-neonatal-sepsis': ('SIDS & Neonatal Sepsis',
                          'https://drive.google.com/file/d/136UZwvaUy9tVVOdE_w2GeLbkKwV7OT1Q/view',
                          538,
                          760)}

FILES=[
 ('GTPAL activity','12653596','DOCX'),
 ('Gestational hypertension activity','12653597','DOCX'),
 ('Labor and Delivery Medications Worksheet','12653598','DOCX'),
 ('Maternity Escape Room','12653594','DOCX'),
 ('Neonatal Jeopardy','12653595','PPTX'),
 ('How to find textbook videos in VitalSource','12653599','DOCX'),
 ('NCLEX tips','12653600','PPTX'),
]
START='<!-- buhler-final-pearls:start -->'
END='<!-- buhler-final-pearls:end -->'

def simple_nursing_plate(slug):
    title, url, width, height = HANDOUTS[slug]
    src = f'../img/previews/{slug}.webp'
    return (
        f'<figure class="buhler-handout"><a href="{escape(url)}"><img src="{src}" '
        f'loading="lazy" decoding="async" width="{width}" height="{height}" alt="{escape(title)}"></a>'
        f'<figcaption>Simple Nursing original · {escape(title)} '
        f'<a href="{escape(url)}">Open full size</a></figcaption></figure>'
    )


def illustrated_pearl(item, visual):
    title, cues, *handouts = visual
    cue_markup = ''.join(
        f'<div><span aria-hidden="true">{escape(icon)}</span><dt>{escape(label)}</dt><dd>{escape(text)}</dd></div>'
        for icon, label, text in cues
    )
    plates = ''.join(simple_nursing_plate(slug) for slug in handouts[0]) if handouts else ''
    return expand_card(
        f'<li class="buhler-pearl"><p>{escape(item)}</p><details class="buhler-visual-toggle" open><summary>Pictures and handouts</summary><div class="buhler-visuals">'
        f'<figure class="buhler-mini"><figcaption><strong>{escape(title)}</strong> '
        f'<span>Study Hub mini infographic</span></figcaption><dl>{cue_markup}</dl></figure>'
        + plates + '</div></details></li>'
    )


def render_buhler_pearls(html):
    topics = ''.join(
        f'<details><summary>{escape(name)}</summary><ul class="buhler-pearl-list">'
        + ''.join(illustrated_pearl(item, visual) for item, visual in zip(items, visuals, strict=True))
        + '</ul></details>'
        for (name, items), visuals in zip(PEARLS, PEARL_VISUALS, strict=True)
    )
    files=''.join(f'<li><a href="{CANVAS}{key}?wrap=1">{escape(label)}</a> '
                  f'<a href="{CANVAS}{key}/download?download_frd=1">Download {kind}</a></li>'
                  for label,key,kind in FILES)
    block=(f'{START}<section class="card buhler-pearls" id="buhler-final-pearls" aria-labelledby="buhler-final-title">'
           '<h2 id="buhler-final-title" class="buhler-pearls-heading"><span><span class="buhler-pearls-name">Buhler’s Pearls</span><span class="buhler-pearls-subtitle">Comprehensive final review</span></span><img src="../assets/study-reviews/buhlers-pearls.webp" width="680" height="340" alt="" decoding="async"></h2>'
           '<p>Open a topic from the semester review or find a handout used in class.</p><div id="buhler-final-recording"><h3>Watch Professor Buhler’s comprehensive final review</h3><p>Dec 2, 2026 · 44 min · Test-taking, contraception, pregnancy assessment, fetal monitoring, labor and nutrition.</p><p><a class="button" href="https://drive.google.com/file/d/19IaAzY1moQjPH9PHnpJXx40eU2umkgzg/view">Watch recording</a> <a class="button" href="https://drive.google.com/file/d/1pCRdSWQYc70URLBaBMrTRItaonFm95UD/view">Open timestamped transcript</a></p></div>'+topics+
           '<h3>Class practice</h3><ul><li>GTPAL, medication matching and fetal-position quizzes.</li>'
           '<li>Perinatal testing and previa-versus-abruption games.</li>'
           '<li>Labor stages, pregnancy complications and newborn assessment cases.</li></ul>'
           '<h3>Canvas resources</h3><ul>'+files+'</ul></section>'+END)
    block += maternal_final_review()
    guide_link = '<a class="button" href="#maternal-final-study-guide">Maternal–newborn final study guide</a>'
    if guide_link not in html:
        html = html.replace('</div></header>', guide_link + '</div></header>', 1)
    if START in html:
        start = html.index(START)
        end = html.index(END, start) + len(END)
        if html.startswith(GUIDE_START, end):
            end = html.index(GUIDE_END, end) + len(GUIDE_END)
        return html[:start] + block + html[end:]
    html=html.replace('</head>','<link rel="stylesheet" href="../assets/study-reviews/buhler-pearls.css"></head>',1)
    action='</div></header>'
    if action in html:
        html=html.replace(action,'<a class="button" href="#buhler-final-pearls">Buhler’s Pearls · Final review</a>'+action,1)
    i=html.index('<!-- exam-mcr:end -->')+len('<!-- exam-mcr:end -->') if '<!-- exam-mcr:end -->' in html else html.index('</header>')+len('</header>')
    return html[:i]+block+html[i:]

if __name__=='__main__':
    page=ROOT/'study-reviews/nur234-final-simple.html'
    page.write_bytes(render_buhler_pearls(page.read_bytes().decode()).encode())
    module=ROOT/'nur234-m14.html'
    src=module.read_bytes()
    marker=b'</header>'
    target=b'<!-- buhler-final-pearls-link -->'
    button=('<p><a style="display:inline-flex;align-items:center;min-height:44px" '
            'href="study-reviews/nur234-final-simple.html#buhler-final-pearls">Buhler’s Pearls and Canvas activities</a></p>').encode()
    if target not in src:
        module.write_bytes(src.replace(marker,marker+target+button,1))
