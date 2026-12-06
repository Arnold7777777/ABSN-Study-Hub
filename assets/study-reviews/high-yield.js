(() => {
  const guide = document.querySelector('.hy-guide');
  if (!guide) return;

  const filters = Array.from(guide.querySelectorAll('input[name="hy-filter"]'));
  const prefix = '#need-to-know-';

  function selectLinkedCategory() {
    if (!location.hash.startsWith(prefix)) return;
    const category = location.hash.slice(prefix.length);
    const target = filters.find(filter => filter.value === category);
    if (target) target.checked = true;
  }

  selectLinkedCategory();
  addEventListener('hashchange', selectLinkedCategory);
  guide.addEventListener('change', event => {
    if (filters.includes(event.target)) {
      history.replaceState(null, '', prefix + event.target.value);
    }
  });
})();
