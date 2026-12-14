/* Shared rendering for the review dashboard and the full-page result view.
   Depends on helpers defined in base.html: esc, icon, pill, human, fmtDate, statusTone. */

function sevClass(s){
  s = String(s || '').toLowerCase();
  if (['critical', 'error', 'high'].includes(s)) return 'err';
  if (['warning', 'medium'].includes(s)) return 'warn';
  return 'info';
}
function statusClass(s){ return statusTone(s); }
function sentence(s){ return esc(human(s)).replace(/^./, c => c.toUpperCase()); }

function compareTable(rows){
  if (!rows.length) return '<p class="muted">No comparison available.</p>';
  return `<table class="data"><thead><tr><th>Party</th><th class="r">Official</th><th class="r">AI read</th><th class="r">Confidence</th><th></th></tr></thead><tbody>${rows.map(r => `
    <tr><td style="font-weight:500">${esc(r.party)}</td><td class="r">${r.manual ?? '—'}</td><td class="r">${r.ai ?? '—'}</td>
    <td class="r muted">${r.vote_confidence != null ? Math.round(r.vote_confidence * 100) + '%' : '—'}</td>
    <td class="r">${pill(r.status, r.status === 'match' ? 'ok' : r.status === 'mismatch' ? 'err' : 'warn')}</td></tr>`).join('')}</tbody></table>`;
}

function checksTable(checks){
  if (!checks.length) return '<p class="muted">No checks recorded.</p>';
  return `<table class="data"><thead><tr><th>Check</th><th>Result</th><th class="r">Expected</th><th class="r">Actual</th></tr></thead><tbody>${checks.map(c => `
    <tr><td>${sentence(c.check || c.name)}${c.message ? `<div class="small muted">${esc(c.message)}</div>` : ''}</td>
    <td>${pill(c.status)}</td><td class="r">${esc(c.expected ?? '—')}</td><td class="r">${esc(c.actual ?? '—')}</td></tr>`).join('')}</tbody></table>`;
}

function flagsTable(flags){
  if (!flags.length) return '<p class="muted">No flags on this result.</p>';
  return `<table class="data"><tbody>${flags.map(f => `
    <tr class="${typeof openFlag === 'function' ? 'click' : ''}" ${typeof openFlag === 'function' ? `onclick="openFlag(${f.id})"` : ''}>
      <td>${sentence(f.flag_type)}<div class="small muted">${esc(f.title || f.description || '')}</div></td>
      <td>${pill(f.severity, sevClass(f.severity))}</td><td>${pill(f.status)}</td></tr>`).join('')}</tbody></table>`;
}

function historyTable(rows){
  if (!rows.length) return '<p class="muted">No history yet.</p>';
  return `<table class="data"><tbody>${rows.map(a => `
    <tr><td style="font-weight:500">${sentence(a.action)}</td><td class="muted small">${esc(a.detail || '')}</td>
    <td class="r muted small" style="white-space:nowrap">${fmtDate(a.created_at)}</td></tr>`).join('')}</tbody></table>`;
}

function mergedHistory(data){
  return [
    ...(data.reviews || []).map(r => ({
      action: r.decision || r.action,
      detail: [r.comment || r.reason, r.previous_status && r.new_status ? `${human(r.previous_status)} → ${human(r.new_status)}` : ''].filter(Boolean).join(' · '),
      created_at: r.created_at
    })),
    ...(data.publications || []).map(p => ({ action: p.publication_status || p.action, detail: p.publication_note || p.detail, created_at: p.published_at || p.created_at })),
    ...(data.audit || [])
  ].sort((a, b) => String(b.created_at || '').localeCompare(String(a.created_at || '')));
}

function rawBlock(label, obj){
  return `<details class="raw"><summary>${esc(label)} ${icon('down')}</summary><pre>${esc(JSON.stringify(obj || {}, null, 2).slice(0, 6000))}</pre></details>`;
}

function imageBlock(path){
  if (!path) return '<p class="muted">No image attached.</p>';
  return `<a href="/${esc(path)}" target="_blank" rel="noopener"><img class="figure-img" src="/${esc(path)}" alt="EC8A sheet"
    onerror="this.parentElement.outerHTML='<p class=&quot;muted&quot;>Image file not available.</p>'"/></a>`;
}

function resultSummary(s){
  const pu = s.polling_unit || {}, off = s.official || {};
  return `<dl class="kv">
    <dt>Polling unit</dt><dd><span class="mono">${esc(pu.code || '')}</span> ${esc(pu.name || '')}</dd>
    <dt>Location</dt><dd>${esc([pu.ward, pu.lga, pu.state].filter(Boolean).join(', ') || '—')}</dd>
    <dt>Registered</dt><dd class="num">${pu.registered_voters ? Number(pu.registered_voters).toLocaleString() : '—'}</dd>
    <dt>Official</dt><dd>${esc(off.full_name || '—')} <span class="muted">${esc(off.email || '')}</span> ${off.is_verified ? pill('verified') : ''}</dd>
    ${s.election?.name ? `<dt>Election</dt><dd>${esc(s.election.name)} <span class="muted">${esc(s.election.date || '')}</span></dd>` : ''}
    <dt>Captured at</dt><dd>${s.lat ? `${Number(s.lat).toFixed(4)}, ${Number(s.lng).toFixed(4)}${s.accuracy ? ` · ±${Math.round(s.accuracy)} m` : ''}` : '—'}</dd>
    ${s.approved_at ? `<dt>Approved</dt><dd>${fmtDate(s.approved_at)} ${s.approval_note ? `<span class="muted">· ${esc(s.approval_note)}</span>` : ''}</dd>` : ''}
    ${s.published_at ? `<dt>Published</dt><dd>${fmtDate(s.published_at)} ${s.publication_note ? `<span class="muted">· ${esc(s.publication_note)}</span>` : ''}</dd>` : ''}
  </dl>`;
}

/* Only offer the moves the backend allows from the current status. */
function resultActions(status){
  const note = '<input id="approvalNote" placeholder="Add a note"/>';
  if (status === 'published') return note + `<button class="btn sm secondary" onclick="resultAction('unpublish')">Unpublish</button>`;
  if (status === 'approved') return note + `<button class="btn sm danger" onclick="resultAction('reject')">Reject</button><button class="btn sm" onclick="resultAction('publish')">Publish</button>`;
  if (status === 'rejected') return note + `<button class="btn sm secondary" onclick="resultAction('review')">Mark reviewed</button>`;
  return note + `${status !== 'reviewed' ? `<button class="btn sm secondary" onclick="resultAction('review')">Mark reviewed</button>` : ''}`
    + `<button class="btn sm danger" onclick="resultAction('reject')">Reject</button><button class="btn sm success" onclick="resultAction('approve')">Approve</button>`;
}

const RESULT_TOASTS = { review: 'Marked reviewed', approve: 'Result approved', reject: 'Result rejected', publish: 'Result published', unpublish: 'Result unpublished' };

async function postResultAction(sid, kind, note){
  const fd = new FormData();
  if (kind === 'review') { fd.append('decision', 'reviewed'); if (note) fd.append('comment', note); }
  else if (note) fd.append('note', note);
  const r = await fetch(`/api/admin/results/${sid}/${kind}`, { method: 'POST', headers: authHeaders(), body: fd });
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof j.detail === 'string' ? j.detail : 'Could not update this result');
  return j;
}
