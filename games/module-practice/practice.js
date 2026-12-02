const STYLES = {
  assessment: {name:'Assessment Score', instructions:'Choose every finding or action that fits. Your practice score counts the decisions you marked correctly.', original:'../apgar/index.html'},
  counting: {name:'Count the Findings', instructions:'Count the clue-and-answer pairs that are correct. Then review the right matches.', original:'../gtpal-practice/index.html'},
  decisions: {name:'Clinic Decisions', instructions:'Make a care decision and read the reason before moving to the next patient.', original:'../burn-clinic.html'},
  stations: {name:'Map and Measure', instructions:'Complete four stations. Each station represents one quarter of this practice map.', original:'../rule-of-nines-game.html'},
  clock: {name:'Clock Practice', instructions:'Make a decision and see how long you took. You can take as much time as you need.', original:'../insulin-clock/index.html'},
  rounds: {name:'Clinical Rounds', instructions:'Review the case, make a nursing decision, and debrief before the next case.', original:'../../game-womens-childrens-hospital.html'},
  map: {name:'Concept Map', instructions:'Tap the concept that belongs with this clue.', original:'../../game-operation-anatomy-lab.html'},
  rescue: {name:'Module Rescue', instructions:'Restore one ship system at a time by solving nursing cases.', original:'../../game-alien-clinical-rescue.html'},
};

const byId = id => document.getElementById(id);
const styles = byId('style');
const courses = byId('course');
const modules = byId('module');
const url = new URL(location.href);
const defaultKey = Object.keys(TOPICS)[0];
let round = 0;
let hits = 0;
let attempts = 0;
let started = 0;
let active;
let previousStates = [];

function node(tag, text, className) {
  const result = document.createElement(tag);
  if (text) result.textContent = text;
  if (className) result.className = className;
  return result;
}

function moduleOptions(course, initial) {
  modules.replaceChildren(...Object.entries(TOPICS).filter(([key]) => key.startsWith(course + '-'))
    .map(([key, deck]) => new Option(deck.short, key)));
  if (TOPICS[initial] && initial.startsWith(course + '-')) modules.value = initial;
}

function mapChallenge(deck, index) {
  const pair = deck.pairs[index % deck.pairs.length];
  const distractors = [...new Set(deck.pairs.map(item => item.a))].filter(answer => answer !== pair.a)
    .slice(0, 3);
  const options = [...distractors];
  const correct = index % (options.length + 1);
  options.splice(correct, 0, pair.a);
  return {prompt:pair.q, options, correct:[correct], rationale:pair.why || pair.q + ' → ' + pair.a};
}

function countingChallenge(deck, index) {
  const pairs = deck.pairs.filter((pair, i, all) => all.findIndex(other => other.a === pair.a) === i);
  const size = Math.min(4, pairs.length);
  const start = index % pairs.length;
  const visible = Array.from({length:size}, (_, i) => pairs[(start + i) % pairs.length]);
  const rotations = [0, ...Array.from({length: Math.max(0, size - 1)}, (_, i) => i + 2)];
  const wrong = rotations[(index + 1) % rotations.length];
  const correct = [];
  const options = visible.map((pair, i) => {
    const paired = i < wrong ? visible[(i + 1) % wrong] : pair;
    if (paired === pair) correct.push(i);
    return pair.q + ' → ' + paired.a;
  });
  return {
    prompt:'How many clues are paired with their correct answers?',
    options,
    correct,
    rationale:visible.map(pair => pair.q + ' → ' + pair.a).join(' • '),
  };
}

function summary() {
  const progress = byId('progress');
  progress.replaceChildren();
  const style = styles.value;
  const isMap = style === 'stations';
  if (isMap || style === 'rescue') {
    const states = node('div', '', 'stations');
    for (let i = 0; i < 4; i++) {
      const name = (isMap ? 'Station ' : 'System ') + (i + 1);
      const result = previousStates[i];
      states.append(node('span', name + (result === true ? ' ✓' : result === false ? ' · Review' : ''),
        result === true ? 'done' : ''));
    }
    progress.append(states);
  }
  progress.append(node('p', 'Round ' + (round + 1) + ' · ' +
    (isMap ? (previousStates.length * 25) + '% of map reviewed · ' : '') +
    hits + ' of ' + attempts + ' correct'));
}

function render(focus = false) {
  const style = styles.value;
  const deck = TOPICS[modules.value];
  const bank = MODULE_CASES[modules.value];
  active = style === 'map' ? mapChallenge(deck, round) : bank[round % bank.length];
  if (style === 'counting') active = countingChallenge(deck, round);
  if (style === 'stations' || style === 'rescue') active = bank[round % 4 % bank.length];
  const numeric = style === 'counting';
  const instruction = STYLES[style].instructions;
  byId('prompt').textContent = active.prompt;
  byId('legend').textContent = numeric ? 'How many options are correct?' :
    active.correct.length > 1 ? 'Select all that apply' : 'Choose one answer';
  byId('instructions').textContent = instruction;
  const answerChoices = numeric
    ? Array.from({length:active.options.length + 1}, (_, i) => String(i))
    : active.options;
  const labels = answerChoices.map((answer, index) => {
    const label = node('label');
    const input = document.createElement('input');
    input.type = numeric || active.correct.length === 1 ? 'radio' : 'checkbox';
    input.name = 'choice';
    input.value = String(index);
    label.append(input, document.createTextNode(answer));
    return label;
  });
  const choices = byId('choices');
  choices.replaceChildren();
  if (numeric) {
    const list = node('ul');
    active.options.forEach(answer => list.append(node('li', answer)));
    choices.append(list);
  }
  choices.append(...labels);
  byId('feedback').replaceChildren();
  byId('check').disabled = false;
  byId('next').hidden = true;
  byId('notes').href = deck.sources[0][1];
  byId('original').href = STYLES[style].original;
  started = performance.now();
  summary();
  if (focus) byId('prompt').focus();
}

function check(event) {
  event.preventDefault();
  if (byId('check').disabled) return;
  const chosen = new FormData(event.currentTarget).getAll('choice').map(Number);
  const feedback = byId('feedback');
  if (!chosen.length) {
    feedback.replaceChildren(node('p','Choose an answer first.'));
    return;
  }
  const style = styles.value;
  const right = style === 'counting'
    ? chosen[0] === active.correct.length
    : chosen.length === active.correct.length && chosen.every(mark => active.correct.includes(mark));
  attempts++;
  hits += Number(right);
  if (style === 'stations' || style === 'rescue') previousStates.push(right);
  const content = [node('strong',right ? 'Correct' : 'Review this answer'),
    node('p',style === 'counting' ? 'Correct pairs · ' + active.correct.length :
      'Answer · ' + active.correct.map(i => active.options[i]).join(' · ')),
    node('p',active.rationale)];
  if (style === 'assessment') {
    const marks = active.options.filter((_, i) => chosen.includes(i) === active.correct.includes(i));
    content.push(node('p','Practice score · ' + marks.length + ' of ' + active.options.length + ' decisions'));
  }
  if (style === 'clock') content.push(node('p','Time taken · ' + Math.round((performance.now() - started) / 1000) + ' seconds'));
  feedback.replaceChildren(...content);
  byId('check').disabled = true;
  byId('next').hidden = false;
  byId('next').focus();
  summary();
}

function reset() {
  round = hits = attempts = 0;
  previousStates = [];
  url.searchParams.set('style', styles.value);
  url.searchParams.set('module', modules.value);
  history.replaceState(null, '', url);
  render();
}

styles.replaceChildren(...Object.entries(STYLES).map(([key, style]) => new Option(style.name, key)));
const courseKeys = [...new Set(Object.keys(TOPICS).map(key => key.split('-')[0]))];
courses.replaceChildren(...courseKeys.map(key => new Option('NUR ' + key.slice(3), key)));
const initial = TOPICS[url.searchParams.get('module')] ? url.searchParams.get('module') : defaultKey;
courses.value = initial.split('-')[0];
moduleOptions(courses.value, initial);
if (Object.hasOwn(STYLES, url.searchParams.get('style'))) styles.value = url.searchParams.get('style');
styles.addEventListener('change', reset);
courses.addEventListener('change', () => { moduleOptions(courses.value); reset(); });
modules.addEventListener('change', reset);
byId('answer').addEventListener('submit', check);
byId('next').addEventListener('click', () => {
  round++;
  if (previousStates.length === 4) previousStates = [];
  render(true);
});
render();
