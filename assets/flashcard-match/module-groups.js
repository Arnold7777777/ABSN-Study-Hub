const MODULE_COURSES = new Set(['nur234','nur235','nur258','nur198','nur175']);
const moduleNumber = label => Number((label.match(/^(?:Week |Module |M)(\d+)/i) || [])[1]) || 0;
const sharedRespiratory = 'M4–6 · Shared respiratory review';
const sharedCardiac = 'M7–8 · Shared cardiac review';
const adultTopics = {
  1:'Older adult', 2:'Fluids and electrolytes', 3:'Perioperative and pain care', 4:'Upper respiratory',
  5:'Lower respiratory and chest care', 6:'Chronic pulmonary disease', 7:'Coronary disease, rhythms and hypertension',
  8:'Heart failure, valves and vascular disorders', 9:'Renal', 10:'Hepatobiliary', 11:'Upper GI', 12:'Lower GI', 13:'Musculoskeletal'
};
const upperResp = /epiglott|epistax|laryngeal|nasal|rhinitis|influenza|peritonsillar|stridor|\bosa\b|obstructive sleep apnea|cpap/i;
const chronicResp = /asthma|bronchodilat|albuterol|copd|barrel chest|emphysema|inhaler|inhaled cortico|beclomethasone|montelukast|salmeterol|spacer|peak flow|theophylline|home oxygen|pursed-lip|cor pulmonale/i;
const lowerResp = /ards|respiratory failure|pleural|pneumothorax|hemothorax|thorac|chest tube|airborne|pneumon|lung cancer|\btb\b|sputum|ethambutol|isoniazid|rifampin|pyrazinamide|quantiferon|ppd|ripe|bronchoscopy|ventilat|intub|endotrache|barotrauma|vasc|atelectasis|vap |pulmonary embolism/i;
const vascularCardiac = /heart failure|cardiomyopathy|valvular|peripheral vascular|endocard|pericard|tamponade|aneurysm|\bdvt\b|digoxin/i;
const coronaryCardiac = /\bacs\b|\bmi\b|angina|\bcad\b|revascular|ecg|rhythm|cardiovers|defibrill|hypertension|nitroglycerin|nitrate|adenosine|amiodarone|statin|pacemaker|\bicd\b|beta blocker/i;
function adultModule(label, category){
 if(label==='M4-6 Resp'){
  if(upperResp.test(category)) return 4;
  if(chronicResp.test(category)) return 6;
  if(lowerResp.test(category)) return 5;
  return sharedRespiratory;
 }
 if(label==='M7-8 Cardiac'){
  if(vascularCardiac.test(category)) return 8;
  if(coronaryCardiac.test(category)) return 7;
  return sharedCardiac;
 }
 return moduleNumber(label);
}
function moduleLabel(number, title){return `Module ${String(number).padStart(2,'0')} · ${title}`}
function moduleOfQuestion(question, course) {
 const label=question.packGroups?.[course]||question.group;
 return course==='nur198'?adultModule(label, question.category):moduleNumber(label);
}
function questionInModule(question, course, module) {
 return (module===14&&(course==='nur175'||course==='nur198'))||moduleOfQuestion(question, course)===module;
}
