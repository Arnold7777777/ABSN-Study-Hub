"""Spell out known clinical initialisms once in each independent teaching card."""
import re
from html import escape, unescape

TERMS = dict(line.split('|', 1) for line in """ABC|airway, breathing and circulation
ABCDE|airway, breathing, circulation, disability and exposure
ACE|angiotensin-converting enzyme
ACS|acute coronary syndrome
ACTH|adrenocorticotropic hormone
ADHD|attention-deficit/hyperactivity disorder
AFE|amniotic fluid embolism
AFP|alpha-fetoprotein
AIDS|acquired immunodeficiency syndrome
AKI|acute kidney injury
ALE|apparent life-threatening event
ALL|acute lymphoblastic leukemia
ALOC|altered level of consciousness
ALT|alanine aminotransferase
ALTE|apparent life-threatening event
AML|acute myeloid leukemia
ANC|absolute neutrophil count
ARDS|acute respiratory distress syndrome
ART|antiretroviral therapy
AST|aspartate aminotransferase
AV|atrioventricular
BID|twice daily
BiPAP|bilevel positive airway pressure
BMI|body mass index
BP|blood pressure
BPH|benign prostatic hyperplasia
BPP|biophysical profile
BPPV|benign paroxysmal positional vertigo
BRUE|brief resolved unexplained event
BUN|blood urea nitrogen
CABG|coronary artery bypass grafting
CAD|coronary artery disease
CAUTI|catheter-associated urinary tract infection
CBC|complete blood count
CCB|calcium channel blocker
CF|cystic fibrosis
CFTR|cystic fibrosis transmembrane conductance regulator
CHF|congestive heart failure
CK|creatine kinase
CKD|chronic kidney disease
CLABSI|central line-associated bloodstream infection
CLL|chronic lymphocytic leukemia
CML|chronic myeloid leukemia
CMV|cytomegalovirus
CNS|central nervous system
COPD|chronic obstructive pulmonary disease
CPAP|continuous positive airway pressure
CPR|cardiopulmonary resuscitation
CRAB|calcium elevation, renal impairment, anemia and bone lesions
CSF|cerebrospinal fluid
CST|contraction stress test
CT|computed tomography
CVS|chorionic villus sampling
DI|diabetes insipidus
DIC|disseminated intravascular coagulation
DKA|diabetic ketoacidosis
DM|diabetes mellitus
DNR|do not resuscitate
DOAC|direct oral anticoagulant
DRE|digital rectal examination
DTR|deep tendon reflex
DVT|deep vein thrombosis
EBV|Epstein–Barr virus
ECG|electrocardiogram
ECMO|extracorporeal membrane oxygenation
ECV|external cephalic version
EDC|estimated date of confinement
EDD|estimated date of delivery
EEG|electroencephalogram
EKG|electrocardiogram
ELISA|enzyme-linked immunosorbent assay
ESRD|end-stage renal disease
ETT|endotracheal tube
FASD|fetal alcohol spectrum disorder
FFP|fresh frozen plasma
FHR|fetal heart rate
FLACC|face, legs, activity, cry and consolability
GBS|group B streptococcus
GCS|Glasgow Coma Scale
GDM|gestational diabetes mellitus
GERD|gastroesophageal reflux disease
GI|gastrointestinal
GTPAL|gravida, term, preterm, abortions and living children
GU|genitourinary
HBIG|hepatitis B immune globulin
HCV|hepatitis C virus
HCT|hematocrit
HELLP|hemolysis, elevated liver enzymes and low platelet count
HF|heart failure
HHS|hyperglycemic hyperosmolar syndrome
HIT|heparin-induced thrombocytopenia
HIV|human immunodeficiency virus
HPV|human papillomavirus
HR|heart rate
HSV|herpes simplex virus
HUS|hemolytic uremic syndrome
ICP|intracranial pressure
ICU|intensive care unit
IM|intramuscular
INR|international normalized ratio
IO|intraosseous
IPV|inactivated poliovirus vaccine
ITP|immune thrombocytopenia
IU|international unit
IUD|intrauterine device
IUPC|intrauterine pressure catheter
IV|intravenous
IVIG|intravenous immunoglobulin
IgA|immunoglobulin A
IgE|immunoglobulin E
IgG|immunoglobulin G
IgM|immunoglobulin M
JVD|jugular venous distention
LFT|liver function test
LMWH|low-molecular-weight heparin
LMP|last menstrual period
LP|lumbar puncture
LUQ|left upper quadrant
MAP|mean arterial pressure
MI|myocardial infarction
MMR|measles, mumps and rubella
MODS|multiple organ dysfunction syndrome
MRI|magnetic resonance imaging
MRSA|methicillin-resistant Staphylococcus aureus
NEC|necrotizing enterocolitis
NG|nasogastric
NICU|neonatal intensive care unit
NIV|noninvasive ventilation
NPO|nothing by mouth
NSAID|nonsteroidal anti-inflammatory drug
NST|nonstress test
OG|orogastric
ORIF|open reduction and internal fixation
OTC|over-the-counter
PAP|positive airway pressure
PCC|prothrombin complex concentrate
PCI|percutaneous coronary intervention
PCOS|polycystic ovary syndrome
PDA|patent ductus arteriosus
PEP|post-exposure prophylaxis
PET|positron emission tomography
PID|pelvic inflammatory disease
PKU|phenylketonuria
PPH|postpartum hemorrhage
PPE|personal protective equipment
PRN|as needed
PSA|prostate-specific antigen
PTH|parathyroid hormone
RBC|red blood cell
RDS|respiratory distress syndrome
RN|registered nurse
ROM|range of motion
RR|respiratory rate
RSV|respiratory syncytial virus
RUQ|right upper quadrant
SATA|select all that apply
SGLT2|sodium-glucose cotransporter 2
SIADH|syndrome of inappropriate antidiuretic hormone secretion
SIDS|sudden infant death syndrome
SOB|shortness of breath
SSRI|selective serotonin reuptake inhibitor
START|Simple Triage and Rapid Treatment
STI|sexually transmitted infection
SVC|superior vena cava
SVT|supraventricular tachycardia
TACO|transfusion-associated circulatory overload
TB|tuberculosis
TBI|traumatic brain injury
TBSA|total body surface area
TIA|transient ischemic attack
TPN|total parenteral nutrition
TRALI|transfusion-related acute lung injury
TRUS|transrectal ultrasound
TSH|thyroid-stimulating hormone
TTP|thrombotic thrombocytopenic purpura
TURP|transurethral resection of the prostate
TZD|thiazolidinedione
UA|urinalysis
UTI|urinary tract infection
VAP|ventilator-associated pneumonia
VF|ventricular fibrillation
VP|ventriculoperitoneal
VRE|vancomycin-resistant enterococci
VSD|ventricular septal defect
VTE|venous thromboembolism
WBC|white blood cell
aPTT|activated partial thromboplastin time
hCG|human chorionic gonadotropin
HbA1c|hemoglobin A1c
SpO₂|peripheral oxygen saturation
Rh|Rhesus
hPL|human placental lactogen
vWF|von Willebrand factor
A1C|hemoglobin A1c
ADH|antidiuretic hormone
ALS|amyotrophic lateral sclerosis
BNP|B-type natriuretic peptide
BPM|beats per minute
CN|cranial nerve
CPOT|Critical-Care Pain Observation Tool
CRP|C-reactive protein
D10W|10% dextrose in water
D5W|5% dextrose in water
DEXA|dual-energy X-ray absorptiometry
DNA|deoxyribonucleic acid
ECF|extracellular fluid
ECT|electroconvulsive therapy
ED|emergency department
EGD|esophagogastroduodenoscopy
ERCP|endoscopic retrograde cholangiopancreatography
ESI|Emergency Severity Index
ESR|erythrocyte sedimentation rate
FVC|forced vital capacity
FEV1|forced expiratory volume in 1 second
G6PD|glucose-6-phosphate dehydrogenase
HDL|high-density lipoprotein
HTN|hypertension
IBS|irritable bowel syndrome
ICD|implantable cardioverter-defibrillator
IDDM|insulin-dependent diabetes mellitus
IOP|intraocular pressure
JIA|juvenile idiopathic arthritis
LBO|large bowel obstruction
LDL|low-density lipoprotein
LPN|licensed practical nurse
LVN|licensed vocational nurse
MAOI|monoamine oxidase inhibitor
MCV|mean corpuscular volume
MDD|major depressive disorder
MEC|Medical Eligibility Criteria
NPH|neutral protamine Hagedorn
NREM|non-rapid eye movement
OCD|obsessive-compulsive disorder
PACU|post-anesthesia care unit
PCA|patient-controlled analgesia
PEEP|positive end-expiratory pressure
PICC|peripherally inserted central catheter
PO|by mouth
POC|point of care
PPI|proton pump inhibitor
PTSD|post-traumatic stress disorder
PTU|propylthiouracil
REM|rapid eye movement
RNA|ribonucleic acid
SBO|small bowel obstruction
STEMI|ST-elevation myocardial infarction
UC|ulcerative colitis
eGFR|estimated glomerular filtration rate
SpO2|peripheral oxygen saturation
PaCO2|partial pressure of arterial carbon dioxide
PaO2|partial pressure of arterial oxygen
ABG|arterial blood gas
ABI|ankle-brachial index
AAP|American Academy of Pediatrics
AGA|appropriate for gestational age
AHA|American Heart Association
AIMS|Abnormal Involuntary Movement Scale
CAM|Confusion Assessment Method
CBT|cognitive behavioral therapy
CHOP|Children’s Hospital of Philadelphia
CIWA-Ar|Clinical Institute Withdrawal Assessment for Alcohol, Revised
CRIES|crying, requires oxygen, increased vital signs, expression and sleeplessness
DDH|developmental dysplasia of the hip
EPDS|Edinburgh Postnatal Depression Scale
GAD-7|Generalized Anxiety Disorder-7 scale
GCT|glucose challenge test
LATCH|latch, audible swallowing, type of nipple, comfort and hold
LGA|large for gestational age
MMSE|Mini-Mental State Examination
MSE|mental status examination
NIH|National Institutes of Health
NIHSS|National Institutes of Health Stroke Scale
NIPS|Neonatal Infant Pain Scale
OGTT|oral glucose tolerance test
PAINAD|Pain Assessment in Advanced Dementia
PERRLA|pupils equal, round and reactive to light and accommodation
PHQ-9|Patient Health Questionnaire-9
POSS|Pasero Opioid-Induced Sedation Scale
PQRST|provocation or palliation, quality, region or radiation, severity and timing
REEDA|redness, edema, ecchymosis, discharge and approximation
SGA|small for gestational age
VEGF|vascular endothelial growth factor""".splitlines())

# These short forms need the topic context to resolve safely.
AMBIGUOUS = {
    'CO': (
        (r'combustion|carbon monoxide|inhalation injury', 'carbon monoxide'),
        (r'cardiac output|hemodynamic monitoring', 'cardiac output'),
    ),
    'FAST': (
        (r'trauma|sonography', 'focused assessment with sonography for trauma'),
        (r'stroke|face droop', 'face drooping, arm weakness, speech difficulty and time to call for help'),
    ),
    'HC': ((r'head circumference|head size|fontanel|growth measures', 'head circumference'),),
    'PE': ((r'embol|dyspnea|\bDVT\b|clot|thrombo', 'pulmonary embolism'),),
    'CVA': (
        (r'tenderness|flank|pyelonephritis', 'costovertebral angle'),
        (r'stroke|infarct|hemiplegia', 'cerebrovascular accident'),
    ),
    'PT': (
        (r'warfarin|coagulation|INR|bleeding', 'prothrombin time'),
        (r'physical therap|rehabilitation', 'physical therapy'),
    ),
    'NS': ((r'bolus|infusion|saline|fluid|dehydration', 'normal saline'),),
}
# Some cards use equally valid spellings or customary alternative definitions.
ALIASES = {
    'ALE': ('apparent life threatening event',),
    'ALTE': ('apparent life threatening event',),
    'IVIG': ('intravenous immune globulin',),
    'JVD': ('jugular venous distension', 'distended neck veins'),
    'ALT': ('alanine transaminase',),
    'AST': ('aspartate transaminase',),
    'DRE': ('digital rectal exam',),
    'GBS': ('group B strep', 'group B streptococcal'),
    'HELLP': ('hemolysis, elevated liver enzymes and low platelets', 'hemolysis, elevated liver enzymes and low platelet counts'),
    'NST': ('non-stress test',),
    'SIADH': ('syndrome of inappropriate secretion of antidiuretic hormone',),
}
TOKEN = re.compile(r'(?<![\w–-])(' + '|'.join(map(re.escape, sorted((*TERMS,*AMBIGUOUS), key=len, reverse=True))) + r')(s)?(?![\w])')
TAG = re.compile(r'(<!--.*?-->|<[^>]+>)', re.S)
SKIP = {'script', 'style', 'svg', 'code', 'pre', 'figcaption', 'cite', 'blockquote'}


def term_for(token, context):
    if token in AMBIGUOUS:
        matches = {term for pattern, term in AMBIGUOUS[token] if re.search(pattern, context, re.I)}
        return next(iter(matches)) if len(matches) == 1 else None
    if token == 'ALL' and not re.search(r'leukemia|lymphoblastic|\bAML\b', context, re.I):
        return None
    if token == 'START' and not re.search(r'triage|mass casualty', context, re.I):
        return None
    if token == 'ED' and re.search('erectile|sildenafil|tadalafil', context, re.I):
        return 'erectile dysfunction'
    if token == 'ALS' and re.search('advanced life support|resuscitation', context, re.I):
        return 'advanced life support'
    if token == 'HIT' and re.search(r'head impulse|vestibular|nystagmus', context, re.I):
        return 'head impulse test'
    if token == 'GBS' and re.search('guillain', context, re.I):
        return 'Guillain–Barré syndrome'
    if token == 'ROM' and re.search('rupture of membranes|amniotomy|membrane rupture', context, re.I):
        return 'rupture of membranes'
    if token == 'IPV' and re.search('intimate partner|domestic violence|abuse screening', context, re.I):
        return 'intimate partner violence'
    return TERMS[token]


def expand_card(markup, *, seen=None, exclude=(), context=None):
    """Expand visible teaching text without rewriting tags, attributes or source captions."""
    parts = TAG.split(markup)
    if context is None:
        context = unescape(' '.join(parts[::2]))
    if seen is None:
        seen = set()
    skipped = []
    visible = ''
    for index, part in enumerate(parts):
        if index % 2:
            if match := re.match(r'<(/?)([\w]+)', part):
                closing, tag = match.groups()
                if tag in SKIP:
                    if closing and skipped and skipped[-1] == tag:
                        skipped.pop()
                    elif not closing and not part.endswith('/>'):
                        skipped.append(tag)
                if tag in {'p','li','dt','dd','summary','h2','h3','h4','br','table','td','th','tr'}:
                    visible = ''
            continue
        if skipped:
            continue
        out = ''
        end = 0
        for match in TOKEN.finditer(part):
            token, plural = match.groups()
            if match.start() < end or token in seen or token in exclude:
                continue
            before = part[:match.start()]
            if token == 'ALL' and re.search(r'(?:select|choose|pick)\s*$', before, re.I):
                continue
            if token in {'IV', 'IM'} and re.search(r'\b(?:stage|type|class|factor|grade|phase|cranial nerve)\s+(?:I(?:I|II)?(?:[–/,-]\s*)?)?$', before, re.I):
                continue
            term = term_for(token, context)
            if not term:
                continue
            if plural and token not in {'ABC'} and not term.endswith('s'):
                term += 's'
            terms = [term, *ALIASES.get(token, ())]
            prior = unescape(' '.join((visible[-170:], before[-170:])))
            tail = part[match.end():]
            if re.search(r'\b(?:' + '|'.join(map(re.escape, terms)) + r')\s*\($', prior, re.I) and tail.startswith(')'):
                seen.add(token)
                continue
            # Labels like “PKU: phenylketonuria” already contain the definition.
            reverse = re.match(r'\s*(?::|=|\bmeans\b|\bstands for\b)\s*(' + '|'.join(map(re.escape, terms)) + r')\b', tail, re.I)
            after = match.end() + (reverse.end() if reverse else 0)
            # Avoid doubling an already written term in headings like “Phenylketonuria: PKU”.
            defined = re.search(r'\b(' + '|'.join(map(re.escape, terms)) + r')\s*[:/–—]\s*$', before, re.I)
            start = defined.start() if defined else match.start()
            # Replace an unexpanded standalone hint such as “(HIT)” inline.
            if before.endswith('(') and tail.startswith(')') and start > end:
                start -= 1
                after += 1
            if start < end:
                continue
            if defined:
                term = defined[1]
            elif not (visible + part[:start]).strip() or re.search(r'[.!?]\s+$', before):
                term = term[0].upper() + term[1:]
            article = re.search(r'\b([Aa]n?)\s+$', part[end:start])
            if article:
                original = article[1]
                desired = 'an' if term[0].lower() in 'aeiou' and not term.lower().startswith('ur') else 'a'
                if original[0].isupper():
                    desired = desired.capitalize()
                out += part[end:start-article.end()+article.start()] + desired + ' '
            else:
                out += part[end:start]
            out += f'{escape(term, quote=False)} ({match[0]})'
            end = after
            seen.add(token)
        parts[index] = out + part[end:]
        visible = (visible + part)[-170:]
    return ''.join(parts)
