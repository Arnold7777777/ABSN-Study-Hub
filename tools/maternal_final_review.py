"""Inline NUR 234 final review adapted from the supplied comprehensive PDF."""
from html import escape

from clinical_abbreviations import expand_card

ORIGINAL = 'https://drive.google.com/file/d/1_CJ6ef9hY5s2DMz3om9Zxttl-CJAjUEA'
START = '<!-- maternal-final:start -->'
END = '<!-- maternal-final:end -->'

MODULES = [
    ('Reproductive life planning', [
        ('Contraception choice', 'Match the method to health history, daily adherence, and pregnancy plans. The pill, patch, and ring can share estrogen-related risks.'),
        ('Combined hormonal methods', 'Review blood pressure, migraine with aura, thromboembolism history, smoking at age 35 or older, and postpartum timing.'),
        ('Barrier or emergency contraception', 'A diaphragm is used with spermicide. Review condom use for STI protection, emergency pills, and the copper IUD.'),
    ]),
    ('Normal pregnancy and fetal development', [
        ('Early sequence', 'Ovulation → fertilization in the ampulla → implantation in the endometrium. Early hCG supports the corpus luteum.'),
        ('Fetal circulation', 'The umbilical vein carries oxygenated blood toward the fetus. The two umbilical arteries carry blood back to the placenta.'),
        ('Three fetal shunts', 'Ductus venosus bypasses much of the liver. The foramen ovale and ductus arteriosus divert blood away from fetal lung circulation.'),
    ]),
    ('Physiological and psychological changes', [
        ('Pregnancy signs', 'Amenorrhea and quickening are presumptive. Cervical changes and hCG are probable. Fetal visualization is a positive sign.'),
        ('Cervical and uterine changes', 'Goodell is a soft cervix. Hegar is a soft lower uterine segment. Chadwick is blue-purple discoloration.'),
        ('Expected versus urgent', 'Review common discomforts. Persistent severe headache, new visual symptoms, sudden dyspnea, or unilateral leg pain calls for prompt assessment.'),
    ]),
    ('Prenatal assessment and fetal surveillance', [
        ('Dating and history', 'Practice Nägele’s rule and GTPAL. Count pregnancies for parity categories and count individual living children.'),
        ('Nonstress test', 'Look for qualifying accelerations. A nonreactive result calls for further evaluation.'),
        ('Testing purpose', 'Compare screening with diagnostic tests. Review the biophysical profile, amniocentesis, and Rh status when planning care.'),
    ]),
    ('Maternal health, nutrition, and infection', [
        ('Nutrition', 'Match weight-gain counseling to prepregnancy BMI. Review folate, iron, food safety, and trimester-specific energy needs.'),
        ('Infections', 'Review how maternal infections affect the fetus and how screening changes care. Group B strep prophylaxis is given during labor when indicated.'),
        ('Medication and vaccine teaching', 'Review each medication, supplement, and vaccine for pregnancy-specific use.'),
    ]),
    ('Labor and birth', [
        ('Stages', 'Dilation → birth of the newborn → delivery of the placenta → immediate recovery. Assess uterine tone and bleeding during recovery.'),
        ('Deceleration clues', 'Early → head compression. Variable → cord compression. Late → reduced uteroplacental perfusion. Interpret the full tracing.'),
        ('Excess contractions with an abnormal fetal heart rate', 'Stop oxytocin if infusing, reposition laterally, assess maternal blood pressure, and escalate per protocol.'),
    ]),
    ('Comfort during labor and birth', [
        ('Nonpharmacological support', 'Use position changes, breathing, light stroking, or sacral counterpressure based on client preference and the clinical situation.'),
        ('Epidural', 'Check maternal blood pressure and fetal response. Recognize hypotension after placement and respond according to protocol.'),
        ('Systemic opioids', 'Review the timing of administration, maternal sedation, and potential neonatal respiratory effects.'),
    ]),
    ('Pregnancy complications and high-risk pregnancy', [
        ('Gestational diabetes', 'Connect maternal glucose control with fetal growth and the newborn’s risk of hypoglycemia.'),
        ('Hypertensive disorders', 'Severe headache, visual changes, or right upper quadrant pain can signal severe disease. HELLP pairs hemolysis and elevated liver enzymes with low platelets.'),
        ('Magnesium sulfate', 'Monitor respirations, reflexes, and urine output. Suspect toxicity with depressed respirations or absent reflexes and stop the infusion.'),
    ]),
    ('Sudden complications of pregnancy', [
        ('Antepartum bleeding', 'Painless bleeding suggests previa. Pain and a rigid uterus suggest abruption. Fetal bradycardia and bleeding after rupture of membranes raise concern for vasa previa.'),
        ('Early pregnancy emergencies', 'Unilateral pelvic pain with shock cues can indicate a ruptured ectopic pregnancy. Review abnormal hCG and ultrasound findings in molar pregnancy.'),
        ('Previa safety', 'Avoid a digital vaginal exam until placenta previa has been excluded. Assess maternal and fetal status.'),
    ]),
    ('Labor complications and surgical interventions', [
        ('Cord prolapse', 'Sudden bradycardia after membrane rupture → call for help, relieve pressure on the cord by elevating the presenting part, and prepare for emergency delivery.'),
        ('Shoulder dystocia', 'Head retracts against the perineum → call for help and prepare for McRoberts and suprapubic pressure.'),
        ('Other emergencies', 'Loss of fetal station with an abnormal tracing suggests uterine rupture. Sudden maternal hypoxia, hypotension, and coagulopathy raise concern for amniotic fluid embolism.'),
    ]),
    ('Normal postpartum care and newborn nutrition', [
        ('Fundus and lochia', 'Expect a firm fundus that descends over time and lochia that changes from rubra to serosa to alba.'),
        ('Boggy fundus', 'For the course scenario, a boggy fundus displaced to the right points to bladder emptying first, then reassessment and massage. A boggy midline fundus points to massage first. Escalate suspected hemorrhage immediately.'),
        ('Feeding', 'Assess latch, swallowing, wet diapers, and weight trend. Review breast milk benefits and signs of inadequate intake.'),
    ]),
    ('Postpartum complications', [
        ('Heavy bleeding', 'A boggy uterus suggests atony. Persistent bright bleeding with a firm uterus suggests trauma. Severe pressure with little visible blood can suggest hematoma.'),
        ('Fever and pain', 'Uterine tenderness with foul lochia suggests endometritis. A localized painful, red breast with systemic symptoms suggests mastitis.'),
        ('Mental health emergency', 'Hallucinations, delusions, or severe confusion postpartum require immediate assessment and safety support.'),
    ]),
    ('Normal and high-risk newborn', [
        ('Breathing', 'Persistent grunting, flaring, or retractions need prompt assessment. With apnea or gasping, prioritize effective ventilation at resuscitation.'),
        ('Temperature and glucose', 'Reduce heat loss. Check glucose promptly when the newborn is jittery or when protocol indicates risk.'),
        ('Jaundice and safety', 'Jaundice in the first 24 hours needs prompt evaluation. Teach back sleeping on a firm, flat surface.'),
    ]),
]

MEDICATIONS = [
    ('Labor and uterine bleeding', [
        ('Oxytocin', 'Induces or augments labor and treats uterine atony. Stop an intrapartum infusion for excessive contractions with an abnormal fetal tracing.'),
        ('Misoprostol and dinoprostone', 'Review cervical ripening and monitor contractions and fetal heart rate. Misoprostol also has postpartum hemorrhage uses.'),
        ('Methylergonovine and carboprost', 'Avoid methylergonovine in hypertension and carboprost in asthma.'),
        ('Tranexamic acid', 'Review its role as an antifibrinolytic in postpartum hemorrhage.'),
    ]),
    ('Hypertension and preterm birth', [
        ('Magnesium sulfate and calcium gluconate', 'Magnesium prevents or treats seizures in preeclampsia/eclampsia. Stop magnesium if toxicity is suspected and prepare calcium gluconate per protocol.'),
        ('Labetalol, hydralazine, and nifedipine', 'Review drugs used for severe hypertension and monitor response. Nifedipine can also be used for tocolysis.'),
        ('Terbutaline and betamethasone', 'Terbutaline reduces uterine contractions. Betamethasone promotes fetal lung maturation and can raise maternal glucose.'),
    ]),
    ('Prenatal and newborn prevention', [
        ('Methotrexate', 'Selected unruptured ectopic pregnancies require follow-up with serial hCG.'),
        ('Rh immune globulin', 'Prevents Rh sensitization in eligible unsensitized Rh-negative patients.'),
        ('Penicillin G', 'Review intrapartum group B strep prophylaxis.'),
        ('Vitamin K and erythromycin', 'Compare newborn bleeding prophylaxis and eye infection prophylaxis.'),
    ]),
]

RECALL = [
    ('Goodell sign', 'Soft cervix'), ('Hegar sign', 'Soft lower uterine segment'),
    ('Chadwick sign', 'Blue-purple cervix or vagina'), ('Expected fetal heart rate baseline', '110–160 beats/min'),
    ('Active-phase threshold in the review', '6 cm'), ('Early decelerations', 'Head compression'),
    ('Variable decelerations', 'Cord compression'), ('Late decelerations', 'Reduced uteroplacental perfusion'),
    ('Moderate variability', 'Generally reassuring in context'),
    ('Tachysystole with abnormal fetal heart rate on oxytocin', 'Stop oxytocin'),
    ('Cord prolapse', 'Call for help and lift the presenting part off the cord'),
    ('Shoulder dystocia', 'McRoberts and suprapubic pressure'),
    ('BP ≥160 systolic or ≥110 diastolic', 'Severe-range pressure and stroke risk'),
    ('Magnesium toxicity', 'Stop the infusion and prepare calcium gluconate per protocol'),
    ('HELLP', 'Hemolysis, elevated liver enzymes, low platelets'),
    ('Painless bleeding and suspected previa', 'Avoid a digital vaginal exam until previa is excluded'),
    ('Painful bleeding with a rigid uterus', 'Suspect abruption'),
    ('Bleeding and fetal bradycardia after membrane rupture', 'Consider vasa previa and fetal blood loss'),
    ('Heavy bleeding with a boggy postpartum fundus', 'Suspect uterine atony'),
    ('Heavy bleeding with a firm postpartum fundus', 'Assess for a laceration or other source'),
    ('Methylergonovine', 'Avoid in hypertension'), ('Carboprost', 'Avoid in asthma'),
    ('Newborn jitteriness', 'Check glucose'), ('Jaundice in the first 24 hours', 'Prompt bilirubin evaluation'),
    ('Newborn apnea or gasping', 'Effective ventilation'),
]

TRAPS = [
    ('Positive hCG', 'Classify it as a probable sign of pregnancy.'),
    ('No proteinuria', 'Review signs of organ dysfunction when evaluating possible preeclampsia.'),
    ('Persistent postpartum bleeding', 'Recheck uterine tone and bleeding source before selecting an intervention.'),
    ('Nonreassuring fetal tracing', 'Correct the underlying cause. Use your course algorithm for emergencies and the clinical protocol in practice.'),
    ('Meconium-stained fluid', 'Assess the newborn’s breathing and tone. Initial resuscitation decisions are based on the newborn’s condition.'),
]


def pearls(items):
    return '<ul class="maternal-final-list">' + ''.join(
        expand_card(f'<li><strong>{escape(cue)}</strong><span>{escape(action)}</span></li>') for cue, action in items
    ) + '</ul>'


def collapsible(title, items):
    return f'<details><summary>{escape(title)}</summary>{pearls(items)}</details>'


def maternal_final_review():
    modules = ''.join(
        collapsible(f'Module {number} · {name}', items)
        for number, (name, items) in enumerate(MODULES, 1)
    )
    medications = ''.join(collapsible(name, items) for name, items in MEDICATIONS)
    recall = ''.join(
        f'<details><summary>{escape(cue)}</summary><p>{escape(answer)}</p></details>'
        for cue, answer in RECALL
    )
    return (
        f'{START}<section id="maternal-final-study-guide" class="card buhler-pearls maternal-final" aria-labelledby="maternal-final-title">'
        '<h2 id="maternal-final-title">Maternal–newborn final study guide</h2>'
        '<p>Modules 1–13 · Adapted from the supplied comprehensive review.</p>'
        '<nav class="maternal-final-jump" aria-label="On-page final review links">'
        '<a href="#maternal-final-modules">Modules</a><a href="#maternal-final-meds">Medications</a>'
        '<a href="#maternal-final-recall">Quick recall</a><a href="#maternal-final-practice">Practice exam</a></nav>'
        '<h3 id="maternal-final-recall">Quick recall · Reveal each answer</h3>'
        f'{recall}<h3 id="maternal-final-modules">Module pearls</h3>{modules}'
        f'<h3 id="maternal-final-meds">Medication pearls</h3>{medications}'
        f'<h3>Common exam traps</h3>{pearls(TRAPS)}'
        '<h3 id="maternal-final-practice">Original 50-question practice exam</h3>'
        '<ul><li>Questions 1–30 · Individual scenarios</li><li>Questions 31–36 · Select all that apply</li>'
        '<li>Questions 37–50 · Unfolding cases, matrix and bow-tie items</li></ul>'
        '<p>The PDF includes the complete questions. The supplied PDF shows the grading screen without the answer key.</p>'
        f'<p><a class="button" href="{ORIGINAL}/view">Open the original guide and practice exam</a></p>'
        '<details class="maternal-final-pdf"><summary>Read the original PDF here</summary>'
        f'<iframe title="Maternal–newborn final study guide and practice exam" src="{ORIGINAL}/preview" loading="lazy" width="640" height="720"></iframe>'
        '</details></section>' + END
    )
