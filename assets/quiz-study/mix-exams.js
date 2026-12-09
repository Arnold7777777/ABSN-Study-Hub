(() => {
  'use strict';

  function shuffle(items) {
    for (let i = items.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [items[i], items[j]] = [items[j], items[i]];
    }
    return items;
  }

  // Rotate through the matching exams so a small set can review each one.
  function mixExams(items) {
    const byExam = new Map();
    for (const item of items) {
      if (!byExam.has(item.exam)) byExam.set(item.exam, []);
      byExam.get(item.exam).push(item);
    }
    let groups = shuffle([...byExam.values()].map(shuffle));
    const mixed = [];
    while (groups.length) {
      for (const group of groups) mixed.push(group.pop());
      groups = groups.filter(group => group.length);
    }
    return mixed;
  }

  window.quizMixExams = mixExams;
})();
