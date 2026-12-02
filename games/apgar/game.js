const components = [
  { name: 'Appearance', scores: ['Pale or blue all over', 'Pink trunk with blue hands and feet', 'Pink throughout'] },
  { name: 'Pulse', scores: ['No heartbeat', 'Heart rate 85 beats per minute', 'Heart rate 130 beats per minute'] },
  { name: 'Grimace', scores: ['No response to stimulation', 'Grimaces with stimulation', 'Coughs or sneezes with stimulation'] },
  { name: 'Activity', scores: ['Limp with no muscle tone', 'Arms and legs have some flexion', 'Active movement with good flexion'] },
  { name: 'Respiration', scores: ['No spontaneous breathing', 'Slow, irregular breathing', 'Strong cry and good respiratory effort'] },
];
const scoreCases = [
  [1, [1, 2, 1, 1, 2]], [5, [1, 2, 2, 2, 2]], [1, [0, 1, 1, 1, 1]],
  [5, [2, 2, 2, 2, 2]], [1, [0, 1, 0, 0, 0]], [5, [1, 2, 1, 2, 1]],
  [1, [1, 2, 2, 1, 2]], [5, [2, 2, 1, 2, 2]],
];
const changeCases = [
  [[1, 2, 2, 1, 2], 3, 2], [[1, 2, 1, 1, 2], 2, 2],
  [[1, 2, 2, 2, 2], 0, 2], [[1, 2, 1, 1, 1], 4, 2],
  [[1, 1, 1, 1, 1], 1, 2], [[1, 2, 2, 2, 2], 4, 1],
];
const byId = id => document.getElementById(id);
const total = scores => scores.reduce((sum, score) => sum + score, 0);
let mode = 'score', index = 0;

function element(tag, text) {
  const node = document.createElement(tag);
  if (text) node.textContent = text;
  return node;
}
function radio(group, value, text) {
  const label = element('label');
  const input = element('input');
  Object.assign(input, {type: 'radio', name: group, value, required: true});
  label.append(input, document.createTextNode(text));
  return label;
}
function render(focus = false) {
  const comparing = mode === 'change';
  byId('score-mode').setAttribute('aria-pressed', String(!comparing));
  byId('change-mode').setAttribute('aria-pressed', String(comparing));
  byId('next').hidden = true;
  byId('check').disabled = false;
  byId('feedback').replaceChildren();
  byId('change').hidden = !comparing;
  byId('change').disabled = !comparing;
  const [minute, scores] = scoreCases[index] || scoreCases[0];
  const [before, changed, after] = changeCases[index] || changeCases[0];
  byId('prompt').textContent = comparing
    ? 'Case ' + (index + 1) + ' · Compare one minute with five minutes'
    : 'Case ' + (index + 1) + ' · Assessment at ' + minute + (minute === 1 ? ' minute' : ' minutes');
  const rows = components.map((component, i) => {
    if (comparing) {
      const row = element('p');
      row.append(element('strong', component.name + ' — '),
        document.createTextNode('1 min: ' + component.scores[before[i]] +
          ' · 5 min: ' + component.scores[i === changed ? after : before[i]]));
      return row;
    }
    const fieldset = element('fieldset');
    const choices = element('div');
    choices.className = 'choices';
    for (let value = 0; value <= 2; value++) choices.append(radio('sign-' + i, value, String(value)));
    fieldset.append(element('legend', component.name), element('p', component.scores[scores[i]]), choices);
    return fieldset;
  });
  byId('findings').replaceChildren(...rows);
  byId('change-options').replaceChildren(...components.map((component, i) => radio('changed', i, component.name)));
  if (focus) byId('prompt').focus();
}
function check(event) {
  event.preventDefault();
  const answers = new FormData(event.currentTarget);
  const feedback = byId('feedback');
  if (mode === 'change') {
    const [before, changed, after] = changeCases[index];
    const correct = Number(answers.get('changed')) === changed;
    const component = components[changed];
    feedback.replaceChildren(element('p',
      (correct ? 'Correct. ' : 'Review this sign. ') + component.name + ' changed from ' + before[changed] +
      ' to ' + after + '. The total changed from ' + total(before) + ' to ' + (total(before) - before[changed] + after) + '.'));
  } else {
    const [, scores] = scoreCases[index];
    const guesses = components.map((_, i) => Number(answers.get('sign-' + i)));
    const correct = scores.filter((value, i) => value === guesses[i]).length;
    const list = element('ul');
    components.forEach((component, i) => list.append(element('li', component.name + ': ' + scores[i] +
      ' points. ' + component.scores[scores[i]] + '. ' + (guesses[i] === scores[i] ? 'Correct.' : 'You chose ' + guesses[i] + '.'))));
    feedback.replaceChildren(element('p', correct + ' of 5 signs correct. Apgar score: ' + total(scores) +
      ' out of 10. Your total: ' + total(guesses) + '.'), list);
  }
  byId('check').disabled = true;
  byId('next').hidden = false;
  for (const input of event.currentTarget.querySelectorAll('input')) input.disabled = true;
  byId('next').focus();
}
function selectMode(nextMode) {
  if (mode === nextMode) return;
  mode = nextMode;
  index = 0;
  render(true);
}
byId('round').addEventListener('submit', check);
byId('score-mode').addEventListener('click', () => selectMode('score'));
byId('change-mode').addEventListener('click', () => selectMode('change'));
byId('next').addEventListener('click', () => {
  index = (index + 1) % (mode === 'score' ? scoreCases.length : changeCases.length);
  render(true);
});
for (const component of components) {
  const guide = element('ul');
  component.scores.forEach((finding, i) => guide.append(element('li', i + ' · ' +
    (component.name === 'Pulse' && i > 0 ? (i === 1 ? 'Present and below 100 beats per minute' : '100 beats per minute or more') : finding))));
  byId('guide').append(element('h3', component.name), guide);
}
render();
