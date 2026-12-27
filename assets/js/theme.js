(function () {
  var root = document.documentElement;
  var toggle = document.querySelector('[data-theme-toggle]');
  if (!toggle) return;
  var icon = toggle.querySelector('.theme-toggle-icon');
  var label = toggle.querySelector('.theme-toggle-label');

  function apply(theme) {
    var dark = theme === 'dark';
    root.dataset.theme = dark ? 'dark' : 'light';
    toggle.setAttribute('aria-pressed', dark ? 'true' : 'false');
    toggle.setAttribute('aria-label', dark ? '切換至淺色模式' : '切換至深色模式');
    toggle.title = dark ? '切換至淺色模式' : '切換至深色模式';
    if (label) label.textContent = dark ? '淺色' : '深色';
    if (icon) icon.textContent = dark ? '☀' : '☾';
  }

  apply(root.dataset.theme === 'dark' ? 'dark' : 'light');
  toggle.addEventListener('click', function () {
    var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    apply(next);
    try { localStorage.setItem('theme', next); } catch (e) {}
  });
})();
