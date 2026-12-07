/* ATI plus/minus scoring for select-all-that-apply questions. */
(function(){
  function grade(picked, key, multi){
    var answers = new Set(key);
    var selected = new Set(picked);
    var right = answers.size > 0 && selected.size === answers.size &&
      [...selected].every(function(choice){ return answers.has(choice); });
    if(!multi) return {right:right, earned:Number(right), possible:1};

    var net = 0;
    selected.forEach(function(choice){ net += answers.has(choice) ? 1 : -1; });
    return {right:right, earned:Math.max(0, net), possible:answers.size};
  }

  function points(result){
    return result.possible === undefined
      ? {earned:Number(!!result.right), possible:1}
      : result;
  }

  function total(results){
    return results.reduce(function(sum, result){
      var credit = points(result);
      sum.earned += credit.earned;
      sum.possible += credit.possible;
      return sum;
    }, {earned:0, possible:0});
  }

  function feedback(result, multi){
    if(!multi) return result.right ? 'Correct' : 'Not quite';
    var verdict = result.right ? 'Correct' : result.earned ? 'Partial credit' : 'Not quite';
    return verdict + ' · ' + result.earned + ' of ' + result.possible + ' points';
  }

  function markCard(card, result, multi){
    var mark = card.querySelector('.qmark');
    mark.textContent = feedback(result, multi);
    mark.className = 'qmark ' + (result.right ? 'ok' : 'no');
    card.querySelector('.qwhy').hidden = false;
    card.dataset.points = JSON.stringify(result);
  }

  function moduleScore(host){
    var cards = Array.from(host.querySelectorAll('.qz'));
    var results = cards.filter(function(card){ return card.dataset.points; })
      .map(function(card){ return JSON.parse(card.dataset.points); });
    if(!results.length) return cards.length + ' questions';
    var sum = total(results);
    return sum.earned + ' of ' + sum.possible + ' points';
  }

  window.quizScoring = {grade:grade, points:points, total:total, feedback:feedback,
                        markCard:markCard, moduleScore:moduleScore};
})();
