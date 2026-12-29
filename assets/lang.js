/* 한/영 전환. 홈과 앱 소개 페이지가 같이 쓴다. */
(function () {
  var root = document.documentElement, saved = null;
  function set(l) { root.setAttribute('data-lang', l); root.lang = l; try { localStorage.setItem('snaplab-lang', l); } catch (e) {} }
  try { saved = localStorage.getItem('snaplab-lang'); } catch (e) {}
  set(saved || ((navigator.language || 'ko').toLowerCase().indexOf('ko') === 0 ? 'ko' : 'en'));
  document.getElementById('lang').addEventListener('click', function () { set(root.lang === 'en' ? 'ko' : 'en'); });
})();
