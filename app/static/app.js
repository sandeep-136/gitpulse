const form = document.getElementById('search-form');
const input = document.getElementById('username');
const statusEl = document.getElementById('status');
const reportEl = document.getElementById('report');

function setStatus(msg, isError) {
  statusEl.textContent = msg || '';
  statusEl.classList.toggle('error', !!isError);
}

function el(tag, cls, text) {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
}

function fmt(n) { return n.toLocaleString('en-IN'); }

function renderStats(summary) {
  const grid = document.getElementById('stats-grid');
  grid.innerHTML = '';
  const stats = [
    [fmt(summary.own_repos), 'Own repos'],
    [fmt(summary.total_stars), 'Stars earned'],
    [fmt(summary.total_forks), 'Forks'],
    [fmt(summary.followers), 'Followers'],
    [fmt(summary.following), 'Following'],
    [fmt(summary.account_age_days), 'Days on GitHub'],
  ];
  for (const [value, label] of stats) {
    const card = el('div', 'stat');
    card.appendChild(el('div', 'value', value));
    card.appendChild(el('div', 'label', label));
    grid.appendChild(card);
  }
}

function renderLanguages(languages) {
  const box = document.getElementById('lang-chart');
  box.innerHTML = '';
  document.getElementById('lang-note').textContent =
    '(primary language across ' + languages.own_repos_counted + ' own repos)';
  const items = languages.items.slice(0, 8);
  if (!items.length) {
    box.appendChild(el('p', 'muted', 'No own repositories found.'));
    return;
  }
  for (const item of items) {
    const row = el('div', 'bar-row');
    row.appendChild(el('span', 'name', item.language));
    const track = el('div', 'bar-track');
    const fill = el('div', 'bar-fill');
    fill.style.width = Math.max(item.share, 2) + '%';
    track.appendChild(fill);
    row.appendChild(track);
    row.appendChild(el('span', 'pct', item.share + '%'));
    row.title = item.repos + ' repo' + (item.repos === 1 ? '' : 's');
    box.appendChild(row);
  }
}

function renderActivity(activity) {
  const box = document.getElementById('activity-chart');
  box.innerHTML = '';
  const days = activity.last_30_days;
  const max = Math.max(1, ...days.map(d => d.events));
  const W = 700, H = 120, bw = W / days.length;
  const svgNS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(svgNS, 'svg');
  svg.setAttribute('viewBox', '0 0 ' + W + ' ' + (H + 18));
  svg.setAttribute('width', '100%');
  days.forEach((d, i) => {
    const h = d.events ? Math.max(3, (d.events / max) * H) : 1;
    const rect = document.createElementNS(svgNS, 'rect');
    rect.setAttribute('x', (i * bw + 1).toFixed(1));
    rect.setAttribute('y', (H - h).toFixed(1));
    rect.setAttribute('width', (bw - 2).toFixed(1));
    rect.setAttribute('height', h.toFixed(1));
    rect.setAttribute('rx', '2');
    rect.setAttribute('fill', d.events ? '#4f9cf9' : '#21262d');
    const title = document.createElementNS(svgNS, 'title');
    title.textContent = d.date + ': ' + d.events + ' event' + (d.events === 1 ? '' : 's');
    rect.appendChild(title);
    svg.appendChild(rect);
    if (i === 0 || i === days.length - 1) {
      const label = document.createElementNS(svgNS, 'text');
      const isLast = i === days.length - 1;
      label.setAttribute('x', isLast ? W : 0);
      label.setAttribute('y', H + 14);
      label.setAttribute('fill', '#8b949e');
      label.setAttribute('font-size', '11');
      label.setAttribute('text-anchor', isLast ? 'end' : 'start');
      label.textContent = d.date.slice(5);
      svg.appendChild(label);
    }
  });
  box.appendChild(svg);

  const chips = document.getElementById('activity-chips');
  chips.innerHTML = '';
  const mk = (html) => { const c = el('span', 'chip'); c.innerHTML = html; chips.appendChild(c); };
  const since = activity.window_start || 'window start';
  mk('<strong>' + fmt(activity.total_events) + '</strong> events since ' + since);
  mk('<strong>' + fmt(activity.active_days) + '</strong> active days in window');
  mk('streak: <strong>' + activity.current_streak_days + '</strong> day' + (activity.current_streak_days === 1 ? '' : 's'));
  if (activity.most_active_weekday) mk('most active: <strong>' + activity.most_active_weekday + '</strong>');
  document.getElementById('activity-note').textContent = activity.window_note;
}

function renderRepos(repos) {
  const box = document.getElementById('repos');
  box.innerHTML = '';
  if (!repos.length) {
    box.appendChild(el('p', 'muted', 'No own public repositories yet.'));
    return;
  }
  for (const r of repos) {
    const div = el('div', 'repo');
    const a = el('a');
    a.href = r.url; a.target = '_blank'; a.rel = 'noopener';
    a.textContent = r.name;
    div.appendChild(a);
    if (r.description) div.appendChild(el('p', 'desc', r.description));
    const meta = el('div', 'meta');
    meta.appendChild(el('span', null, '★ ' + fmt(r.stars)));
    meta.appendChild(el('span', null, '⑂ ' + fmt(r.forks)));
    meta.appendChild(el('span', null, r.language));
    if (r.updated_at) meta.appendChild(el('span', null, 'updated ' + r.updated_at.slice(0, 10)));
    div.appendChild(meta);
    box.appendChild(div);
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const username = input.value.trim();
  if (!username) return;
  form.querySelector('button').disabled = true;
  reportEl.classList.add('hidden');
  setStatus('Fetching live data from GitHub…');
  try {
    const resp = await fetch('/api/analyze/' + encodeURIComponent(username));
    const data = await resp.json();
    if (!resp.ok) throw new Error(data.detail || 'Something went wrong.');
    document.getElementById('avatar').src = data.profile.avatar_url;
    document.getElementById('display-name').textContent = data.profile.name || data.profile.login;
    const link = document.getElementById('profile-link');
    link.href = data.profile.url;
    link.textContent = '@' + data.profile.login;
    document.getElementById('bio').textContent = data.profile.bio || '';
    const metaBits = [];
    if (data.profile.location) metaBits.push(data.profile.location);
    if (data.profile.created_at) metaBits.push('joined ' + data.profile.created_at.slice(0, 10));
    document.getElementById('meta').textContent = metaBits.join(' · ');
    renderStats(data.summary);
    renderLanguages(data.languages);
    renderActivity(data.activity);
    renderRepos(data.top_repos);
    reportEl.classList.remove('hidden');
    setStatus('');
    reportEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (err) {
    setStatus(err.message, true);
  } finally {
    form.querySelector('button').disabled = false;
  }
});
