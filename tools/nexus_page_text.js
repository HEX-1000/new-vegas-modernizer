// Read one Nexus mod page through the user's signed-in browser (Claude in Chrome, javascript_tool).
// Nexus returns 403 to automated reads, and the page-text tool returns only the footer of a mod page.
// Run this on https://www.nexusmods.com/<game>/mods/<id>: it fetches the description, files, posts and
// bugs tabs with the page's own session, replaces the page body with one <article> of plain text, and
// returns the section sizes. Then read the page text. Nothing is downloaded or posted.
// Files: main, optional, update and miscellaneous files with version, date, size and a summary of the
// archive's file tree (counts by extension, every file that is not an animation, mesh, texture or sound).
// Text is cut where noted: changelogs 2500 characters, posts 9000, one text node 1200.
(async () => {
  const tgt = k => { const a = document.querySelector('#mod-page-tab-' + k + ' a'); return a ? a.dataset.target : null; };
  const get = async u => {
    if (!u) return '';
    const r = await fetch(u, { headers: { 'X-Requested-With': 'XMLHttpRequest' }, credentials: 'include' });
    return await r.text();
  };
  const JUNK = /^(Add a reply|0 \/ 5000|Use emoticons|Submit|Cancel|Report|Reply|Locked|Sticky|Add comment|Add a new comment|premium|supporter|member|[\d,]+ kudos|Preview file contents|Version history|Unique DLs|Total DLs|-|Report Abuse|Donate|Track|Tracking|Endorse|Vote|Add media|Add images|Link a new video|Download:|Sort by)$/;
  const budget = (el, n) => {
    const w = el.ownerDocument.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    let used = 0, node, cut = false;
    while ((node = w.nextNode())) {
      if (used > n) { if (!cut) { node.nodeValue = ' [cut here] '; cut = true; } else node.nodeValue = ''; continue; }
      used += node.nodeValue.trim().length;
    }
  };
  const san = (html, pre) => {
    const d = new DOMParser().parseFromString(html, 'text/html');
    d.querySelectorAll('script,style,img,svg,iframe,noscript,form,input,button,select,textarea,video,link').forEach(e => e.remove());
    d.querySelectorAll('a[href*="/mods/"]').forEach(a => {
      const m = (a.getAttribute('href') || '').match(/nexusmods\.com\/([a-z0-9]+)\/mods\/(\d+)/) || (a.getAttribute('href') || '').match(/^\/([a-z0-9]+)\/mods\/(\d+)/);
      if (m && a.textContent.trim()) a.append(' [' + m[1] + ' ' + m[2] + ']');
    });
    d.querySelectorAll('li[class*="sticky"]').forEach(li => li.prepend('[STICKY] '));
    if (pre) pre(d);
    d.querySelectorAll('*').forEach(e => {
      if (!e.children.length && JUNK.test((e.textContent || '').trim())) { e.remove(); return; }
      [...e.attributes].forEach(a => e.removeAttribute(a.name));
    });
    const w = d.createTreeWalker(d.body, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = w.nextNode())) {
      let t = n.nodeValue.replace(/https?:\/\/\S+/g, m => m.split('?')[0]);
      if (t.length > 1200) t = t.slice(0, 1200) + ' [cut]';
      n.nodeValue = t;
    }
    return d.body.innerHTML;
  };
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');

  const [descHtml, filesHtml, postsHtml, bugsHtml] = await Promise.all(['description', 'files', 'posts', 'bugs'].map(k => get(tgt(k))));

  const desc = san(descHtml, d => {
    d.querySelectorAll('dl.accordion > dt').forEach(dt => {
      const t = dt.textContent.trim();
      const dd = dt.nextElementSibling;
      if (/^(Permissions and credits|Donations|Translations)/.test(t)) { if (dd && dd.tagName === 'DD') dd.remove(); dt.remove(); }
      else if (/^Changelogs/.test(t) && dd) budget(dd, 2500);
    });
  });

  // Files, as a list of our own.
  const fd = new DOMParser().parseFromString(filesHtml, 'text/html');
  let cat = '', old = 0;
  const rows = [];
  for (const el of fd.querySelectorAll('.file-category-header h2, dt[data-id]')) {
    if (el.tagName === 'H2') { cat = el.textContent.trim(); continue; }
    if (/old|archiv/i.test(cat)) { old++; continue; }
    const dd = el.nextElementSibling;
    const de = dd && dd.querySelector('.files-description');
    const pv = dd && dd.querySelector('.btn-ajax-content-preview');
    rows.push({
      cat, name: el.dataset.name, version: el.dataset.version,
      date: new Date(el.dataset.date * 1000).toISOString().slice(0, 10), sizeKB: el.dataset.size,
      desc: de ? de.textContent.trim().replace(/\s+/g, ' ').slice(0, 600) : '', pv: pv ? { ...pv.dataset } : null,
    });
  }
  const flat = (n, p, acc) => { (n.children || []).forEach(c => { const q = p + c.name; if (c.type === 'directory') flat(c, q + '/', acc); else acc.push(q); }); return acc; };
  const tree = async pv => {
    if (!pv) return 'tree: no preview';
    try {
      const r = await fetch('https://file-metadata.nexusmods.com/file/nexus-files-s3-meta/' + pv.gid + '/' + pv.mid + '/' + encodeURIComponent(pv.url) + '.json');
      if (!r.ok) return 'tree: HTTP ' + r.status;
      const paths = flat(await r.json(), '', []);
      const ext = {};
      paths.forEach(p => { const e = (p.match(/\.([A-Za-z0-9]+)$/) || [0, 'none'])[1].toLowerCase(); ext[e] = (ext[e] || 0) + 1; });
      const heavy = /\.(kf|nif|dds|wav|ogg|mp3|psa|tga|png|jpg|lip|egm|egt|tri)$/i;
      return 'tree: ' + paths.length + ' files; by extension ' + JSON.stringify(ext) + '; other files: ' +
        paths.filter(p => !heavy.test(p)).slice(0, 40).join(' | ') + '; sample: ' + paths.filter(p => heavy.test(p)).slice(0, 5).join(' | ');
    } catch (e) { return 'tree: failed ' + e.message; }
  };
  const trees = await Promise.all(rows.map((r, i) => i < 10 ? tree(r.pv) : 'tree: not read'));
  const files = rows.map((r, i) => '<p>FILE [' + esc(r.cat) + '] ' + esc(r.name) + ' | version ' + esc(r.version) + ' | ' + r.date + ' | ' + r.sizeKB + ' KB | archive ' + esc(r.pv ? r.pv.url : '?') +
    '<br>description: ' + esc(r.desc) + '<br>' + esc(trees[i]) + '</p>').join('') + '<p>old files not listed: ' + old + '</p>';

  const posts = san(postsHtml, d => budget(d.body, 9000));
  const bugs = san(bugsHtml, d => budget(d.body, 3500));
  const top = san(document.querySelector('#pagetitle').outerHTML + document.querySelector('#fileinfo').outerHTML);

  document.body.innerHTML = '<article><h1>MOD ' + location.pathname + '</h1><h2>SECTION top</h2>' + top +
    '<h2>SECTION description</h2>' + desc + '<h2>SECTION files</h2>' + files +
    '<h2>SECTION posts</h2>' + posts + '<h2>SECTION bugs</h2>' + bugs + '</article>';
  return JSON.stringify({ description: desc.length, files: rows.length, old, posts: posts.length, bugs: bugs.length });
})()
