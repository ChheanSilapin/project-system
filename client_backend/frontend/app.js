(() => {
  const qs = (sel, el = document) => el.querySelector(sel);
  const qsa = (sel, el = document) => Array.from(el.querySelectorAll(sel));

  const form = qs('#client_form');
  const componentsContainer = qs('#components_container');
  const addComponentBtn = qs('#add_component_btn');
  const previewBtn = qs('#preview_btn');
  const submitBtn = qs('#submit_btn');
  const previewEl = qs('#json_preview');
  const copyBtn = qs('#copy_json_btn');
  const resultEl = qs('#result');
  const apiBaseInput = qs('#api_base');
  const idempotencyInput = qs('#idempotency_key');
  const saveApiBtn = qs('#save_api_btn');

  // Persist API base
  const defaultBase = localStorage.getItem('api_base') || 'http://localhost:8000';
  apiBaseInput.value = defaultBase;
  saveApiBtn.addEventListener('click', () => {
    const v = apiBaseInput.value.trim();
    if (!v) return;
    localStorage.setItem('api_base', v);
    toast('API base saved');
  });

  // Helpers
  function toast(msg) {
    resultEl.textContent = msg;
    setTimeout(() => (resultEl.textContent = ''), 4000);
  }

  function validUrl(str) {
    if (!str) return true;
    try { new URL(str); return true; } catch { return false; }
  }

  function parseIds(value) {
    if (!value) return [];
    return value
      .split(',')
      .map(s => s.trim())
      .filter(Boolean)
      .map(n => Number(n))
      .filter(n => Number.isInteger(n) && n >= 0);
  }

  function componentToModel(el) {
    const code = qs('input[name="code"]', el).value.trim();
    const repo_url = qs('input[name="repo_url"]', el).value.trim();
    const app_url = qs('input[name="app_url"]', el).value.trim();
    const hosting_provider = qs('input[name="hosting_provider"]', el).value.trim();
    const server_url = qs('input[name="server_url"]', el).value.trim();
    const developer_ids_raw = qs('input[name="developer_ids"]', el).value;
    const developer_ids = parseIds(developer_ids_raw);
    const hosting = hosting_provider || server_url ? { provider: hosting_provider || null, server_url: server_url || null } : undefined;
    return { code, repo_url: repo_url || undefined, app_url: app_url || undefined, hosting, developer_ids };
  }

  function collectPayload() {
    const fd = new FormData(form);
    const name = (fd.get('name') || '').toString().trim();
    const email = (fd.get('email') || '').toString().trim();
    const phone = (fd.get('phone') || '').toString().trim();
    const description = (fd.get('description') || '').toString().trim();
    const project_name = (fd.get('project_name') || '').toString().trim();
    const planning_url = (fd.get('planning_url') || '').toString().trim();
    const status = (fd.get('status') || 'planned').toString();
    const start_at = (fd.get('start_at') || '').toString();
    const completed_at = (fd.get('completed_at') || '').toString();

    const components = qsa('.component', componentsContainer).map(componentToModel);
    return {
      name,
      email,
      phone: phone || undefined,
      project_name,
      planning_url: planning_url || undefined,
      description: description || undefined,
      start_at: start_at || undefined,
      completed_at: completed_at || undefined,
      status,
      components
    };
  }

  function showPreview() {
    const payload = collectPayload();
    previewEl.textContent = JSON.stringify(payload, null, 2);
  }

  function uniq(arr) { return Array.from(new Set(arr)); }

  function validate(payload) {
    let ok = true;
    // Clear errors
    qsa('input').forEach(i => i.classList.remove('error'));

    function mark(el) { ok = false; el.classList.add('error'); }

    // Required basics
    const nameEl = qs('input[name="name"]');
    if (!payload.name) mark(nameEl);

    const emailEl = qs('input[name="email"]');
    if (!payload.email || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email)) mark(emailEl);

    const pnEl = qs('input[name="project_name"]');
    if (!payload.project_name) mark(pnEl);

    const planEl = qs('input[name="planning_url"]');
    if (payload.planning_url && !validUrl(payload.planning_url)) mark(planEl);

    const startEl = qs('input[name="start_at"]');
    const doneEl = qs('input[name="completed_at"]');
    if (payload.start_at && payload.completed_at && payload.start_at > payload.completed_at) {
      mark(startEl); mark(doneEl);
    }

    // Components
    if (!payload.components || payload.components.length === 0) {
      ok = false; toast('At least one component is required');
    }
    const codes = [];
    qsa('.component').forEach((el) => {
      const codeEl = qs('input[name="code"]', el);
      const code = codeEl.value.trim();
      if (!/^[A-Za-z0-9_-]{2,32}$/.test(code)) mark(codeEl);
      codes.push(code);

      const repoEl = qs('input[name="repo_url"]', el);
      const appEl = qs('input[name="app_url"]', el);
      const serverEl = qs('input[name="server_url"]', el);
      if (repoEl.value && !validUrl(repoEl.value)) mark(repoEl);
      if (appEl.value && !validUrl(appEl.value)) mark(appEl);
      if (serverEl.value && !validUrl(serverEl.value)) mark(serverEl);
    });
    if (uniq(codes).length !== codes.length) { ok = false; toast('Component codes must be unique'); }
    return ok;
  }

  async function submitForm(e) {
    e.preventDefault();
    const payload = collectPayload();
    showPreview();
    if (!validate(payload)) return;

    const base = (apiBaseInput.value || '').trim() || 'http://localhost:8000';
    const url = base.replace(/\/$/, '') + '/clients/with_project';
    const headers = { 'Content-Type': 'application/json' };
    const idem = idempotencyInput.value.trim();
    if (idem) headers['Idempotency-Key'] = idem;

    submitBtn.disabled = true;
    resultEl.textContent = 'Submitting…';
    try {
      const res = await fetch(url, { method: 'POST', headers, body: JSON.stringify(payload) });
      const text = await res.text();
      let body; try { body = JSON.parse(text); } catch { body = text; }
      if (!res.ok) {
        resultEl.textContent = `Error ${res.status}: ` + (typeof body === 'string' ? body : JSON.stringify(body));
      } else {
        resultEl.textContent = 'Success: ' + JSON.stringify(body);
      }
    } catch (err) {
      resultEl.textContent = 'Network error: ' + (err?.message || String(err));
    } finally {
      submitBtn.disabled = false;
    }
  }

  function addComponent(prefill) {
    const tpl = qs('#component_template');
    const node = tpl.content.firstElementChild.cloneNode(true);
    const removeBtn = qs('button.remove', node);
    removeBtn.addEventListener('click', () => node.remove());

    if (prefill) {
      qs('input[name="code"]', node).value = prefill.code || '';
      qs('input[name="repo_url"]', node).value = prefill.repo_url || '';
      qs('input[name="app_url"]', node).value = prefill.app_url || '';
      qs('input[name="hosting_provider"]', node).value = (prefill.hosting && prefill.hosting.provider) || '';
      qs('input[name="server_url"]', node).value = (prefill.hosting && prefill.hosting.server_url) || '';
      qs('input[name="developer_ids"]', node).value = (prefill.developer_ids || []).join(',');
    }
    componentsContainer.appendChild(node);
  }

  // Events
  addComponentBtn.addEventListener('click', () => addComponent());
  previewBtn.addEventListener('click', showPreview);
  form.addEventListener('submit', submitForm);
  copyBtn.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(previewEl.textContent || '');
      toast('JSON copied');
    } catch {
      toast('Copy failed');
    }
  });

  // Seed with two sample components for convenience
  addComponent({ code: 'FRONTEND', hosting: { provider: 'vercel' } });
  addComponent({ code: 'BACKEND', hosting: { provider: 'aws' } });
  showPreview();
})();
