from html import escape
from pathlib import Path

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

def render_buhler_pearls(html):
    if START in html:
        return html
    topics=''.join('<details><summary>'+escape(name)+'</summary><ul>'+
                   ''.join('<li>'+escape(item)+'</li>' for item in items)+'</ul></details>' for name,items in PEARLS)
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
