// Renderuje poradnik.html do PDF i sprawdza, czy treść żadnej strony nie nachodzi na stopkę.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome' });
  const p = await b.newPage();
  await p.goto('file://' + path.resolve('poradnik.html'));
  await p.evaluate(() => document.fonts.ready);
  // polska typografia: jednoliterowe spójniki/przyimki nie zostają na końcu wiersza
  await p.evaluate(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) w.currentNode.nodeValue = w.currentNode.nodeValue.replace(/(^|[\s(„])([aiouwzAIOUWZ]) /g, '$1$2\u00A0'); });
  const bledy = await p.evaluate(() => [...document.querySelectorAll('.strona')].flatMap((s, i) => {
    const granica = (s.querySelector('.stopka, .zastrzezenie, .autor') || s).getBoundingClientRect().top;
    const dno = s.getBoundingClientRect().bottom;
    return [...s.children].filter(e => !e.matches('.stopka, .zastrzezenie, .autor'))
      .filter(e => e.getBoundingClientRect().bottom > Math.min(granica, dno) - 2)
      .map(e => `strona ${i + 1}: ${e.className || e.tagName} wychodzi poza obszar`);
  }));
  const fonty = await p.evaluate(() => [...document.fonts].map(f => f.family + ' ' + f.weight + ' ' + f.status));
  console.log(fonty.join('\n'));
  await p.pdf({ path: 'Poradnik-jak-kupic-mieszkanie-bez-stresu.pdf', printBackground: true, preferCSSPageSize: true });
  await b.close();
  if (bledy.length) { console.error(bledy.join('\n')); process.exit(1); }
})();
