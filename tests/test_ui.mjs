import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import vm from 'node:vm';

import { getBackendStatus, requestAnswer } from '../ui/dist/chat-api.js';
import {
  createLiveExchange,
  createReferenceExchange,
  createSessionExport,
} from '../ui/dist/chat-session.js';

const testCase = { id: 'TC-X', question: 'Refund?', rule_ids: ['APP-01'] };
const result = {
  answer: 'When did you buy it?',
  decision: 'clarify',
  rule_ids: ['APP-01'],
  model: 'test-model',
  latency_ms: 100,
};

test('chat request sends only the question and its explicit context', async (t) => {
  const calls = [];
  t.mock.method(globalThis, 'fetch', async (...args) => {
    calls.push(args);
    return Response.json(result);
  });

  assert.deepEqual(await requestAnswer('Refund?', ''), result);
  const [url, options] = calls[0];
  assert.equal(url, '/api/chat');
  assert.equal(options.method, 'POST');
  assert.deepEqual(JSON.parse(options.body), { question: 'Refund?', scenario_context: '' });
  assert.ok(options.signal instanceof AbortSignal);
  assert.equal(calls.length, 1);
});

test('chat errors propagate without retries or reference substitution', async (t) => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => {
    return Response.json({ error: 'Limit reached' }, { status: 429 });
  });
  await assert.rejects(requestAnswer('Refund?', 'Synthetic context'), /Limit reached/);
  assert.equal(fetch.mock.callCount(), 1);
});

test('backend detection rejects a static HTML preview', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => {
    return new Response('<html>Preview</html>', { headers: { 'Content-Type': 'text/html' } });
  });
  await assert.rejects(getBackendStatus(), /No backend/);
});

test('backend detection returns configuration without claiming a verified connection', async (t) => {
  const status = { configured: true, connection_verified: false, model: 'test-model' };
  t.mock.method(globalThis, 'fetch', async () => Response.json(status));
  assert.deepEqual(await getBackendStatus(), status);
});

test('live messages include context and model metadata when created', () => {
  const exchange = createLiveExchange('Refund?', result, testCase, 'Synthetic facts');
  assert.deepEqual(exchange, [
    { role: 'user', text: 'Refund?', case_id: 'TC-X', provenance: 'User question' },
    {
      role: 'generated', text: result.answer, case_id: 'TC-X',
      provenance: 'Live hosted-model output; not evaluated',
      result, scenario_context: 'Synthetic facts',
    },
  ]);
});

test('reference messages remain distinct from model output', () => {
  const exchange = createReferenceExchange(testCase, 'Draft example');
  assert.equal(exchange[1].role, 'reference');
  assert.equal(exchange[1].text, 'Draft example');
  assert.equal(exchange[1].provenance, 'AI-drafted reference example; not model output');
  assert.equal('result' in exchange[1], false);
  assert.equal('scenario_context' in exchange[1], false);
  assert.equal(createSessionExport(exchange, 'test').mode, 'reference_only');
});

test('mixed session exports retain history and deduplicate actual models', () => {
  const messages = [
    ...createReferenceExchange(testCase, 'Draft example'),
    ...createLiveExchange('Refund?', result, null, ''),
    ...createLiveExchange('Another question', result, null, ''),
  ];
  const snapshot = JSON.stringify(messages);
  const exported = createSessionExport(messages, 'test-version');
  assert.equal(exported.mode, 'contains_live_model_outputs');
  assert.deepEqual(exported.models, ['test-model']);
  assert.equal(exported.evaluation_run, false);
  assert.equal(exported.dataset_version, 'test-version');
  assert.equal(exported.messages.length, 6);
  assert.equal(JSON.stringify(messages), snapshot);
  assert.ok(Number.isFinite(Date.parse(exported.exported_at)));
});

// Minimal DOM boundary for controller tests; these do not test browser layout.
class Element {
  children = [];
  listeners = new Map();
  classList = { toggle() {} };
  value = '';
  disabled = false;
  hidden = true;

  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  get lastElementChild() { return this.children.at(-1); }
  addEventListener(event, listener) { this.listeners.set(event, listener); }
  setAttribute() {}
  removeAttribute() {}
  focus() {}
  scrollIntoView() {}
  click() {}
  remove() {}
  async dispatch(event) {
    return this.listeners.get(event)?.({ preventDefault() {}, target: this });
  }
}

async function loadController(answerProvider, options = {}) {
  const nodes = new Map();
  const select = (selector) => {
    if (!nodes.has(selector)) nodes.set(selector, new Element());
    return nodes.get(selector);
  };
  select('#answer-mode').value = 'reference';
  select('#export-button').disabled = true;
  const requirements = JSON.parse(await readFile(new URL('../ui/dist/requirements.json', import.meta.url)));
  const dataset = JSON.parse(await readFile(new URL('../ui/dist/cases.json', import.meta.url)));
  const savedAnswers = JSON.parse(await readFile(new URL('../ui/dist/reference-answers.json', import.meta.url)));
  const referenceAnswers = Object.hasOwn(options, 'referenceAnswers')
    ? options.referenceAnswers
    : savedAnswers;
  const downloads = [];
  const context = vm.createContext({
    document: {
      querySelector: select,
      querySelectorAll: () => [],
      createElement: () => new Element(),
      createTextNode: (text) => ({ textContent: text }),
      body: new Element(),
    },
    window: { addEventListener() {} },
    location: { hash: '' },
    matchMedia: () => ({ matches: true }),
    Blob,
    AbortSignal,
    URL: { createObjectURL(blob) { downloads.push(blob); return 'blob:test'; }, revokeObjectURL() {} },
    setTimeout() {},
    fetch: async (url, requestOptions) => {
      if (url === '/api/status') return Response.json({ configured: false });
      if (url === '/api/chat') {
        const request = JSON.parse(requestOptions.body);
        return Response.json(await answerProvider(request.question, request.scenario_context));
      }
      if (url === './reference-answers.json') {
        return { ok: !options.referenceAnswersUnavailable, json: async () => referenceAnswers };
      }
      return { ok: true, json: async () => url.includes('requirements') ? requirements : dataset };
    },
    getBackendStatus: async () => (options.backendStatus || { configured: false }),
    requestAnswer: answerProvider,
    createLiveExchange,
    createReferenceExchange,
    createSessionExport,
  });
  let source = await readFile(new URL('../ui/dist/app.js', import.meta.url), 'utf8');
  source = source.replace(/^import .*;\n/gm, '');
  vm.runInContext(`globalThis.ready = (async () => {\n${source}\n})();`, context);
  await context.ready;
  if (!options.expectLoadFailure) assert.equal(select('#loading-error').hidden, true);
  return { select, dataset, downloads, referenceAnswers };
}

test('reference submit, export and reset preserve the visible session', async () => {
  const page = await loadController(() => { throw new Error('Reference mode must not call the model'); });
  await page.select('#sample-buttons').children[0].dispatch('click');
  await page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#messages').children.length, 2);
  assert.equal(page.select('#export-button').disabled, false);
  await page.select('#export-button').dispatch('click');
  const exported = JSON.parse(await page.downloads[0].text());
  assert.equal(exported.mode, 'reference_only');
  assert.equal(exported.messages.length, 2);
  assert.equal(exported.messages[1].case_id, 'TC-01');

  await page.select('#reset-button').dispatch('click');
  assert.equal(page.select('#messages').children.length, 0);
  assert.equal(page.select('#export-button').disabled, true);
  assert.equal(page.select('#question').value, '');
  assert.equal(page.select('#welcome').hidden, false);
});

test('editing a reference data entry changes the displayed and exported answer', async () => {
  const references = JSON.parse(await readFile(new URL('../ui/dist/reference-answers.json', import.meta.url)));
  references['TC-01'] = 'A reference edited by a human reviewer.';
  const page = await loadController(() => {
    throw new Error('Reference mode must not call the model');
  }, { referenceAnswers: references });
  await page.select('#sample-buttons').children[0].dispatch('click');
  await page.select('#question-form').dispatch('submit');
  const displayedAnswer = page.select('#messages').lastElementChild.children[1].textContent;
  assert.equal(displayedAnswer, references['TC-01']);
  await page.select('#export-button').dispatch('click');
  const exported = JSON.parse(await page.downloads[0].text());
  assert.equal(exported.messages[1].text, references['TC-01']);
  assert.equal(exported.messages[1].role, 'reference');
  assert.equal('result' in exported.messages[1], false);
});

test('unavailable reference data shows the loading error and disables submission', async () => {
  const page = await loadController(() => {
    throw new Error('Incomplete data must not trigger a model request');
  }, { referenceAnswersUnavailable: true, expectLoadFailure: true });
  assert.equal(page.select('#loading-error').hidden, false);
  assert.equal(page.select('#send-button').disabled, true);
  assert.equal(page.select('#case-filter').disabled, true);
});

test('missing, blank and malformed reference entries fail loading', async (t) => {
  const references = JSON.parse(await readFile(new URL('../ui/dist/reference-answers.json', import.meta.url)));
  const missingAnswer = { ...references };
  delete missingAnswer['TC-01'];
  const invalidData = [
    { name: 'null mapping', answers: null },
    { name: 'array instead of mapping', answers: [] },
    { name: 'missing TC-01', answers: missingAnswer },
    { name: 'blank TC-01', answers: { ...references, 'TC-01': ' \t\n' } },
  ];
  for (const { name, answers: referenceAnswers } of invalidData) {
    await t.test(name, async () => {
      const page = await loadController(() => {
        throw new Error('Invalid data must not trigger a model request');
      }, { referenceAnswers, expectLoadFailure: true });
      assert.equal(page.select('#loading-error').hidden, false);
      assert.equal(page.select('#send-button').disabled, true);
    });
  }
});

test('editing a sample sends a custom question without inherited scenario facts', async () => {
  const calls = [];
  const page = await loadController(async (...args) => { calls.push(args); return result; });
  await page.select('#sample-buttons').children[0].dispatch('click');
  page.select('#answer-mode').value = 'live';
  page.select('#question').value = 'My custom question';
  await page.select('#question-form').dispatch('submit');
  assert.deepEqual(calls, [['My custom question', '']]);
  await page.select('#export-button').dispatch('click');
  const exported = JSON.parse(await page.downloads[0].text());
  assert.equal(exported.messages[1].case_id, null);
  assert.equal(exported.messages[1].scenario_context, '');
  assert.deepEqual(exported.messages[1].result, result);
});

test('an unchanged case uses its explicit context instead of dataset defaults', async () => {
  const calls = [];
  const page = await loadController(async (...args) => { calls.push(args); return result; });
  const index = page.dataset.cases.findIndex((item) => item.id === 'TC-26');
  const chosenCase = page.dataset.cases[index];
  await page.select('#case-list').children[index].lastElementChild.dispatch('click');
  page.select('#answer-mode').value = 'live';
  await page.select('#question-form').dispatch('submit');
  assert.deepEqual(calls, [[chosenCase.question, chosenCase.scenario_context]]);
});

test('a failed live request restores controls and records no fabricated answer', async () => {
  const page = await loadController(async () => { throw new Error('Limit reached'); });
  page.select('#answer-mode').value = 'live';
  page.select('#question').value = 'Refund?';
  await page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#question-error').textContent, 'Limit reached');
  assert.equal(page.select('#question-error').hidden, false);
  assert.equal(page.select('#messages').children.length, 0);
  assert.equal(page.select('#export-button').disabled, true);
  for (const selector of ['#send-button', '#reset-button', '#answer-mode']) {
    assert.equal(page.select(selector).disabled, false);
  }
});

test('pending requests block duplicate submits and retain the selected scenario', async () => {
  let resolveAnswer;
  const calls = [];
  const page = await loadController((...args) => {
    calls.push(args);
    return new Promise((resolve) => { resolveAnswer = resolve; });
  });
  await page.select('#sample-buttons').children[0].dispatch('click');
  page.select('#answer-mode').value = 'live';
  const pending = page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#send-button').disabled, true);
  await page.select('#question-form').dispatch('submit');
  assert.equal(calls.length, 1);
  assert.equal(calls[0][1], page.dataset.base_facts);
  await page.select('#sample-buttons').children[1].dispatch('click');
  resolveAnswer(result);
  await pending;
  await page.select('#export-button').dispatch('click');
  const exported = JSON.parse(await page.downloads[0].text());
  assert.equal(exported.messages[1].case_id, 'TC-01');
  assert.equal(exported.messages[1].scenario_context, page.dataset.base_facts);
  assert.equal(page.select('#send-button').disabled, false);
});


test('Gemini backend labels live output with the selected provider', async () => {
  const page = await loadController(async () => ({ ...result, provider: 'Gemini', model: 'gemini-test' }), {
    backendStatus: { configured: true, provider: 'Gemini', model: 'gemini-test' },
  });
  assert.equal(page.select('#answer-mode option[value="live"]').textContent, 'Live AI · Gemini');
  assert.match(page.select('#mode-notice').textContent, /Sent to Gemini/);
  page.select('#question').value = 'Refund?';
  await page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#connection-status').textContent, 'Connected to Gemini');
});

test('OpenAI backend labels live output with the selected provider', async () => {
  const page = await loadController(async () => ({ ...result, provider: 'OpenAI', model: 'gpt-6.1-terra' }), {
    backendStatus: { configured: true, provider: 'OpenAI', model: 'gpt-6.1-terra' },
  });
  assert.equal(page.select('#answer-mode option[value="live"]').textContent, 'Live AI · OpenAI');
  assert.match(page.select('#mode-notice').textContent, /Sent to OpenAI/);
  page.select('#question').value = 'Refund?';
  await page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#connection-status').textContent, 'Connected to OpenAI');
});

test('DeepSeek backend labels live output with the selected provider', async () => {
  const page = await loadController(async () => ({ ...result, provider: 'DeepSeek', model: 'deepseek-flash' }), {
    backendStatus: { configured: true, provider: 'DeepSeek', model: 'deepseek-flash' },
  });
  assert.equal(page.select('#answer-mode option[value="live"]').textContent, 'Live AI · DeepSeek');
  assert.match(page.select('#mode-notice').textContent, /Sent to DeepSeek/);
  page.select('#question').value = 'Refund?';
  await page.select('#question-form').dispatch('submit');
  assert.equal(page.select('#connection-status').textContent, 'Connected to DeepSeek');
});
