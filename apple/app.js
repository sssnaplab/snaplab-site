/* 앱 데이터는 정식 사이트와 같은 ../apps.json 하나만 쓴다. */
(function () {
  var root = document.documentElement, $ = function (id) { return document.getElementById(id); };
  var GROUP = 'https://groups.google.com/g/snaplab-testers';

  /* 언어 (정식 사이트와 같은 저장 키) */
  function setLang(l) { root.setAttribute('data-lang', l); root.lang = l; try { localStorage.setItem('snaplab-lang', l); } catch (e) {} }
  var saved = null; try { saved = localStorage.getItem('snaplab-lang'); } catch (e) {}
  setLang(saved || ((navigator.language || 'ko').toLowerCase().indexOf('ko') === 0 ? 'ko' : 'en'));
  $('lang').addEventListener('click', function () { setLang(root.lang === 'en' ? 'ko' : 'en'); });

  /* 카카오톡 안에서 열면 Chrome 으로 보낸다 */
  if (/KAKAOTALK/i.test(navigator.userAgent || '')) {
    root.classList.add('in-kakao');
    var ext = 'kakaotalk://web/openExternal?url=' + encodeURIComponent(location.href.split('#')[0] + '#join');
    document.querySelectorAll('.open-ext').forEach(function (a) { a.href = ext; });
    location.href = ext;
  }

  var STATUS = {
    live:      { c: 'ok',   rank: 0, ko: '정식 출시', en: 'Released' },
    releasing: { c: 'wait', rank: 1, ko: '정식 출시 검토 중', en: 'Release in review' },
    open:      { c: 'ok',   rank: 2, ko: '테스터 모집 중', en: 'Open to testers' },
    request:   { c: 'ok',   rank: 3, ko: '신청 후 테스트', en: 'Test on request' },
    review:    { c: 'wait', rank: 4, ko: '테스트 검토 중', en: 'Test in review' },
    full:      { c: 'ok',   rank: 5, ko: '테스터 모집 완료', en: 'Testers full' },
    dev:       { c: 'dev',  rank: 6, ko: '개발 중', en: 'In development' }
  };
  var CATS = [
    { id: 'kids',  ko: '어린이·교육', en: 'Kids', note: { ko: '아이와 함께 쓰는 교육 게임과 과학 탐험. 광고와 결제가 없습니다.', en: 'Learning games and science explorers. No ads or purchases.' } },
    { id: 'tools', ko: '생활 도구', en: 'Tools', note: { ko: '매일 꺼내 쓰는 도구. 회원가입이 없습니다.', en: 'Tools for every day. No sign-ups.' } },
    { id: 'games', ko: '게임', en: 'Games', note: { ko: '12세 이상용 게임에는 판타지 폭력이 있습니다. 광고가 포함되어 있습니다.', en: 'Games marked 12+ contain fantasy violence. These games include ads.' } }
  ];
  /* apps.json 에 page.shots 가 없는 앱 중 이 페이지에서만 크게 보여 줄 앱 */
  var EXTRA = {
    'cosmic-zoom': { shots: ['apple/img/cosmic-zoom-1.jpg', 'apple/img/cosmic-zoom-2.jpg', 'apple/img/cosmic-zoom-3.jpg'], orient: 'portrait' },
    'times-jump':  { shots: ['apple/img/times-jump-1.jpg', 'apple/img/times-jump-2.jpg', 'apple/img/times-jump-3.jpg'], orient: 'landscape' }
  };

  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function bi(o) { return o.ko === o.en ? esc(o.ko) : '<span lang="ko">' + esc(o.ko) + '</span><span lang="en">' + esc(o.en) + '</span>'; }
  function lb(ko, en) { return bi({ ko: ko, en: en }); }
  function icon(a) { return '<div class="icon">' + (a.icon.indexOf('svg:') === 0 ? '<svg aria-hidden="true"><use href="#' + esc(a.icon.slice(4)) + '"/></svg>' : '<img src="../' + esc(a.icon) + '" alt="">') + '</div>'; }
  function media(a) { return a.page || EXTRA[a.id]; }
  function hasAds(a) { return (a.spec || []).some(function (r) { return r.k.en === 'Ads'; }); }
  function st(a) { return STATUS[a.status] || STATUS.dev; }
  function testUrl(a) { return 'https://play.google.com/apps/testing/' + a.package; }
  function storeUrl(a) { return 'https://play.google.com/store/apps/details?id=' + a.package; }
  function mailUrl(a) { return 'mailto:snaplabpresent@gmail.com?subject=' + encodeURIComponent('[테스터 신청] ' + a.short.ko) + '&body=' + encodeURIComponent('참여할 Gmail 주소: \n'); }
  function action(a) {
    if (a.status === 'live') return { href: storeUrl(a), s: ['받기', 'Get'], l: ['Google Play에서 받기', 'Get It on Google Play'] };
    if (a.status === 'open' || a.status === 'releasing') return { href: testUrl(a), s: ['참여', 'Join'], l: ['테스트 참여하기', 'Join the Test'] };
    if (a.status === 'request') return { href: mailUrl(a), s: ['신청', 'Ask'], l: ['메일로 참여 신청하기', 'Request by Email'] };
    return null;
  }

  function row(a) {
    var act = action(a), s = st(a);
    return '<div class="row"><button class="open" type="button" data-id="' + esc(a.id) + '" aria-haspopup="dialog">' + icon(a) +
      '<span class="txt"><strong>' + bi(a.short) + (a.age ? '<em class="age">' + esc(a.age) + '</em>' : '') + '</strong>' + bi(a.pitch) + '</span></button>' +
      '<div class="side">' + (act ? '<a class="get" href="' + esc(act.href) + '">' + lb(act.s[0], act.s[1]) + '</a>' : '<span class="state ' + s.c + '">' + (a.status === 'review' ? lb('검토 중', 'In review') : bi(s)) + '</span>') +
      (hasAds(a) ? '<small>' + lb('광고 포함', 'Has ads') + '</small>' : '') + '</div></div>';
  }
  function tile(a) {
    var m = media(a), land = m.orient === 'landscape';
    return '<article class="tile"><div class="head">' + row(a) + '</div><button class="shots' + (land ? ' land' : '') + '" type="button" tabindex="-1" aria-hidden="true" data-id="' + esc(a.id) + '">' +
      m.shots.slice(0, land ? 1 : 3).map(function (s) { return '<img src="../' + esc(s) + '" alt="" loading="lazy">'; }).join('') + '</button></article>';
  }

  function sheet(a) {
    var s = st(a), act = action(a), m = media(a), note = '';
    if (a.status === 'open' || a.status === 'releasing') note = lb('먼저 테스터 그룹에 가입하고, “테스터 되기”를 누른 뒤 1~2시간 뒤에 설치해 주세요.', 'Join the tester group first, tap “Become a tester”, then install 1–2 hours later.') + ' <a href="' + GROUP + '">' + lb('그룹 가입하기', 'Join the group') + '</a>';
    if (a.status === 'request') note = lb('폰의 Gmail 주소를 보내 주시면 등록해 드립니다.', 'Send us the Gmail address on your phone and we will add it.');
    if (a.status === 'review') note = lb('Google 검토가 끝나면 테스트에 참여할 수 있습니다.', 'You can join once Google finishes its review.');
    if (a.status === 'full') note = lb('테스터 모집이 끝났습니다. 정식 출시 때 만나요.', 'Tester spots are full. See you at the public release.');
    var specs = [{ k: { ko: '상태', en: 'Status' }, h: '<span class="' + s.c + '">' + bi(s) + '</span>' }, { k: { ko: '버전', en: 'Version' }, h: esc(a.version) }]
      .concat((a.spec || []).map(function (r) { return { k: r.k, h: bi(r.v) }; }));
    return '<div class="top">' + icon(a) + '<div><h2 id="sheet-h">' + bi(a.name) + (a.age ? '<span class="age">' + esc(a.age) + '</span>' : '') + '</h2><p class="pitch">' + bi(a.pitch) + '</p></div></div>' +
      (act || a.video ? '<div class="act">' : '<div>') + (act ? '<a class="btn" href="' + esc(act.href) + '">' + lb(act.l[0], act.l[1]) + '</a>' : '') +
      (a.video ? '<a class="more" href="https://youtube.com/shorts/' + esc(a.video) + '" target="_blank" rel="noopener">' + lb('영상 보기', 'Watch the video') + '</a>' : '') + '</div>' +
      (note ? '<p class="note">' + note + '</p>' : '') +
      (m ? '<div class="strip' + (m.orient === 'landscape' ? ' land' : '') + '" tabindex="0" role="group" aria-label="Screenshots">' + m.shots.map(function (x, i) { return '<img src="../' + esc(x) + '" alt="' + esc(a.short.en) + ' ' + (i + 1) + '" loading="lazy">'; }).join('') + '</div>' : '') +
      '<h3>' + lb('특징', 'Features') + '</h3>' + ['ko', 'en'].map(function (l) { return '<ul lang="' + l + '">' + a.features[l].map(function (f) { return '<li>' + esc(f) + '</li>'; }).join('') + '</ul>'; }).join('') +
      '<h3>' + lb('정보', 'Information') + '</h3><dl>' + specs.map(function (r) { return '<div><dt>' + bi(r.k) + '</dt><dd>' + r.h + '</dd></div>'; }).join('') + '</dl>';
  }

  function render(d) {
    var apps = d.apps.slice().sort(function (x, y) { return st(x).rank - st(y).rank; });
    var dlg = $('sheet'), cat = 'kids';
    function byId(id) { return apps.filter(function (a) { return a.id === id; })[0]; }

    /* 첫 화면: 12+ 게임과 개발 중인 앱은 뺀다 (라인업 분리 원칙) */
    $('home').innerHTML = apps.filter(function (a) { return a.cat !== 'games' && a.status !== 'dev'; }).map(function (a) {
      return '<button type="button" data-id="' + esc(a.id) + '" aria-haspopup="dialog">' + icon(a) + '<span>' + bi(a.short) + '</span></button>'; }).join('');

    var cats = CATS.filter(function (c) { return apps.some(function (a) { return a.cat === c.id; }); });
    $('seg').innerHTML = cats.map(function (c) { return '<button type="button" role="tab" aria-controls="panel" data-c="' + c.id + '">' + bi(c) + '</button>'; }).join('');
    function show(c) {
      cat = c;
      $('seg').querySelectorAll('button').forEach(function (b) { var on = b.dataset.c === c; b.setAttribute('aria-selected', String(on)); b.tabIndex = on ? 0 : -1; });
      $('note').innerHTML = bi(cats.filter(function (x) { return x.id === c; })[0].note);
      var mine = apps.filter(function (a) { return a.cat === c; }), rest = mine.filter(function (a) { return !media(a); });
      $('features').innerHTML = mine.filter(media).map(tile).join('');
      $('list').innerHTML = rest.map(row).join('');
      $('list').hidden = !rest.length;
    }
    $('seg').addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) show(b.dataset.c); });
    $('seg').addEventListener('keydown', function (e) {
      var step = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!step) return;
      var ids = cats.map(function (c) { return c.id; }); show(ids[(ids.indexOf(cat) + step + ids.length) % ids.length]);
      $('seg').querySelector('[aria-selected="true"]').focus();
    });

    function open(id) {
      var a = byId(id); if (!a) return;
      $('sheet-body').innerHTML = sheet(a);
      if (!dlg.open) dlg.showModal();
      dlg.scrollTop = 0; history.replaceState(null, '', '#' + id);
    }
    document.addEventListener('click', function (e) { var b = e.target.closest('button[data-id]'); if (b) open(b.dataset.id); });
    dlg.querySelector('.close').addEventListener('click', function () { dlg.close(); });
    dlg.addEventListener('click', function (e) { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener('close', function () { history.replaceState(null, '', location.pathname + location.search); });

    var nn = apps.filter(function (a) { return !a.internet; }).length;
    document.querySelectorAll('.nn').forEach(function (n) { n.textContent = nn; });
    document.querySelectorAll('.total').forEach(function (n) { n.textContent = apps.length; });
    $('links').innerHTML = apps.filter(function (a) { return a.status === 'open' || a.status === 'releasing' || a.status === 'request'; }).map(function (a) {
      return '<a href="' + esc(action(a).href) + '"><span>' + bi(a.short) + '</span><small class="' + st(a).c + '">' + bi(st(a)) + '</small></a>'; }).join('');

    show('kids');
    var h = location.hash.slice(1), linked = byId(h);
    if (linked) { show(linked.cat); open(h); } else if (h && $(h)) $(h).scrollIntoView();
  }

  fetch('../apps.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(render).catch(function () {
    $('note').textContent = '앱 목록을 불러오지 못했어요. 새로고침해 주세요. / Could not load the apps. Please refresh.';
    $('list').hidden = true;
  });
})();
