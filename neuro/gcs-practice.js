/* Adult scoring practice using the guide table and the Glasgow Coma Scale assessment aid. */
(() => {
  const panel = document.querySelector('#gcs-practice');
  const stage = panel.querySelector('.gcs-stage');
  const groups = [
    ['Eye opening', [
      ['Eyes remain closed even with sound and pressure. No injury prevents opening.', 'No opening to either stimulus scores 1 when nothing interferes with testing.'],
      ['The patient ignores a spoken request but opens both eyes with fingertip pressure.', 'Pressure is needed to open the eyes. A voice alone does not produce a response.'],
      ['The patient’s eyes are closed until you call their name. They open immediately.', 'Hearing a voice triggers eye opening. The eyes were closed before the sound.'],
      ['You walk into the room and see the patient’s eyes open before you speak.', 'The eyes open spontaneously. No sound or physical stimulus is needed for this response.']
    ]],
    ['Verbal response', [
      ['The patient makes no sound despite stimulation. Nothing prevents speaking.', 'There is no audible response, even a moan, and the patient can be assessed.'],
      ['The patient groans when stimulated but produces no recognizable words.', 'A moan or groan is audible, but you cannot identify any spoken words.'],
      ['The patient says “chair” and “purple” but cannot carry on a conversation.', 'Individual words are recognizable, but they do not form a meaningful conversation.'],
      ['The patient answers in sentences but says they are at home instead of in the hospital.', 'The patient can carry on a conversation but is confused about where they are.'],
      ['The patient gives their correct name, the hospital location and today’s date.', 'Accurate answers about person, place and time demonstrate orientation during the assessment.']
    ]],
    ['Motor response', [
      ['There is no limb movement with pressure. No injury or medication limits movement.', 'No limb moves in response to pressure, and nothing interferes with motor testing.'],
      ['In response to pressure, both arms straighten rigidly at the elbows.', 'The elbows extend in response to pressure. Remember that extension scores below abnormal flexion.'],
      ['Both arms slowly bend tightly across the chest with clenched thumbs in response to pressure.', 'Slow, stereotyped bending toward the chest indicates abnormal flexion, often called decorticate posturing.'],
      ['The arm quickly pulls away from fingertip pressure. The patient never reaches for the stimulus.', 'Rapid withdrawal is normal flexion. The arm pulls away without seeking the source.'],
      ['The patient cannot follow commands but reaches above the collarbone to push away the examiner’s hand applying shoulder pressure.', 'Purposefully reaching toward the stimulus to remove it is localization. Watch where the hand goes.'],
      ['When asked, the patient raises two fingers and then makes a fist.', 'Performing both requested movements shows the patient understands and follows a two-part command.']
    ]]
  ];
  const cases = [[3,4,5], [2,2,4], [4,5,6], [1,1,2]];
  const all = [[3,4,2,1], [4,3,5,2,1], [5,4,6,3,2,1]]
    .flatMap((order, group) => order.map(score => ({group, score})))
    .concat(cases.map(parts => ({parts, score: parts.reduce((a,b) => a+b)})));
  let queue, missed, index;
  const letters = 'EVM';
  function element(parent, tag, text) {
    const node = document.createElement(tag);
    node.textContent = text;
    parent.append(node);
    return node;
  }
  function button(parent, label, click) {
    const b = element(parent,'button',label);
    b.type = 'button';
    b.onclick = click;
    return b;
  }
  function start(items, focus = true) {
    queue = items;
    missed = [];
    index = 0;
    render(focus);
  }
  function render(focus) {
    stage.replaceChildren();
    const title = element(stage,'h3','');
    title.tabIndex = -1;
    if (index === queue.length) {
      title.textContent = 'You scored ' + (index - missed.length) + ' of ' + index;
      if (missed.length) button(stage,'Retry missed (' + missed.length + ')', () => start(missed));
      button(stage,'Practice all again', () => start(all));
    } else {
      const {group, score, parts} = queue[index];
      title.textContent = (index+1) + ' of ' + queue.length + ' · ' + (parts ? 'Total score' : groups[group][0]);
      if (parts) {
        const list = element(stage,'ul','');
        parts.forEach((value,i) => element(list,'li',groups[i][1][value-1][0]));
      } else element(stage,'p',groups[group][1][score-1][0]);
      element(stage,'p','What is the Glasgow Coma Scale (GCS) ' + (parts ? 'total' : groups[group][0].toLowerCase() + ' score') + '?');
      const answers = element(stage,'div','');
      answers.className = 'gcs-answers';
      const options = parts ? Array.from({length:4},(_,i) => Math.min(12,Math.max(3,score-1-index%2))+i)
                            : groups[group][1].map((_,i) => i+1);
      const result = element(stage,'div','');
      function grade(value, chosen) {
        if (result.childElementCount) return;
        const ok = value === score;
        if (!ok) missed.push(queue[index]);
        for (const b of answers.children) {
          b.disabled = true;
          if (+b.value === score) b.className = 'right';
          else if (b === chosen) b.className = 'wrong';
        }
        const heading = element(result,'h4', (ok ? 'Correct! ' : 'You chose ' + value + '. Correct score: ') + (parts ? score : letters[group]+score));
        heading.tabIndex = -1;
        if (parts) {
          element(result,'p',parts.map((v,i) => letters[i]+v).join(' + ') + ' = ' + score);
          const list = element(result,'ul','');
          parts.forEach((v,i) => element(list,'li',letters[i]+v+' — '+groups[i][1][v-1][1]));
        } else element(result,'p',groups[group][1][score-1][1]);
        const more = element(result,'details','');
        element(more,'summary','Why the other scores don’t fit');
        const list = element(more,'ul','');
        for (const v of options.filter(v => v !== score)) {
          element(list,'li',v+' — '+(parts ? 'That total is '+Math.abs(v-score)+' too '+(v>score?'high':'low')+'. Add the three best responses once each: '+parts.join(' + ')+' = '+score+'.' : groups[group][1][v-1][1]));
        }
        button(result,index+1 === queue.length ? 'See results' : 'Next question', () => { index++; render(true); });
        heading.focus({preventScroll:true});
        if (result.getBoundingClientRect().bottom > innerHeight) heading.scrollIntoView({block:'center'});
      }
      options.forEach((v,i) => {
        const b = button(answers,String.fromCharCode(65+i)+'. '+v, () => grade(v,b));
        b.value = v;
      });
      const link = element(stage,'a','Where this is taught ↓');
      link.href = '#gcs-score-table';
    }
    if (focus) { title.focus({preventScroll:true}); panel.scrollIntoView({block:'start'}); }
  }
  start(all,false);
})();
