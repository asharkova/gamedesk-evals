let activeProvider = "Groq";
import { getBackendStatus, requestAnswer } from './chat-api.js';
import { createLiveExchange, createReferenceExchange, createSessionExport } from './chat-session.js';

const select = (selector) => document.querySelector(selector);
const elements = {
  question: select('#question'),
  error: select('#question-error'),
  messages: select('#messages'),
  welcome: select('#welcome'),
  details: select('#case-details'),
  export: select('#export-button'),
  answerMode: select('#answer-mode'),
  send: select('#send-button'),
  reset: select('#reset-button'),
  connectionStatus: select('#connection-status'),
};
const labels = {
  eligible_to_request: 'Eligible to request',
  not_eligible_under_standard_policy: 'Outside standard eligibility',
  clarify: 'More information needed',
  refer_to_support: 'Refer to official support',
  out_of_scope: 'Outside project scope',
};
const messageHeadings = {
  user: 'YOU',
  generated: 'GAMEDESK / AI',
  reference: 'GAMEDESK / EXAMPLE',
};

let requirements;
let dataset;
let referenceAnswers;
let rulesById;
let selectedCase = null;
let session = [];
let pending = false;

function node(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function sourceLink(rule) {
  return requirements.sources[rule.source] || '#sources';
}

function createRuleLink(rule, className = '', label = rule.id) {
  const link = node('a', className, label);
  link.href = sourceLink(rule);
  if (rule.source) {
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
  }
  return link;
}

function navigate(view) {
  const names = { assistant: 'Assistant', cases: 'Test cases', sources: 'Policy sources' };
  const resolved = names[view] ? view : 'assistant';
  document.querySelectorAll('.view').forEach((section) => {
    section.hidden = section.id !== `${resolved}-view`;
  });
  document.querySelectorAll('.nav-button').forEach((button) => {
    const active = button.dataset.view === resolved;
    button.classList.toggle('active', active);
    if (active) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  });
  select('#view-title').textContent = names[resolved];
}

function showCase(testCase) {
  selectedCase = testCase;
  elements.question.value = testCase.question;
  elements.error.hidden = true;
  const authorLabel = testCase.created_by === 'Anna (project owner)'
    ? 'Scenario by Anna'
    : 'AI draft · unreviewed';
  elements.details.replaceChildren(
    node('span', 'draft-label', authorLabel),
    node('div', 'tiny-label', `${testCase.id} / ${testCase.category.replaceAll('_', ' ')}`),
    node('h3', 'case-title', `Expected: ${labels[testCase.decision]}`),
  );
  for (const identifier of testCase.rule_ids) {
    const rule = rulesById.get(identifier);
    const block = node('div', 'rule-reference');
    const label = rule.id + (rule.source ? ' ↗' : ' · app rule');
    block.append(createRuleLink(rule, '', label), node('p', '', rule.requirement));
    elements.details.append(block);
  }
  location.hash = 'assistant';
  navigate('assistant');
  elements.question.focus({ preventScroll: true });
}

function renderMessage(message, testCase) {
  const { role, text, result } = message;
  const article = node('article', `message ${role}`);
  article.append(
    node('div', 'message-heading', messageHeadings[role]),
    node('p', '', text),
  );
  if (role !== 'user') {
    const links = node('div', 'message-rules');
    const identifiers = result ? result.rule_ids : testCase.rule_ids;
    for (const identifier of identifiers) {
      const rule = rulesById.get(identifier);
      if (rule) links.append(createRuleLink(rule, 'rule-link'));
    }
    const provenance = result
      ? `${result.model} · ${result.latency_ms} ms · Not evaluated`
      : `${testCase.id} · ${testCase.created_by || 'AI draft'} · Example answer`;
    article.append(links, node('div', 'message-meta', provenance));
  }
  elements.messages.append(article);
}

function appendExchange(exchange, testCase) {
  session.push(...exchange);
  for (const message of exchange) renderMessage(message, testCase);
  elements.welcome.hidden = true;
  elements.export.disabled = false;
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
  elements.messages.lastElementChild.scrollIntoView({
    behavior: reducedMotion ? 'instant' : 'smooth',
    block: 'nearest',
  });
}

function showError(message) {
  elements.error.textContent = message;
  elements.error.hidden = false;
}

function setRequestPending(isPending) {
  pending = isPending;
  for (const control of [elements.send, elements.reset, elements.answerMode]) {
    control.disabled = isPending;
  }
}

function setMode() {
  const live = elements.answerMode.value === 'live';
  select('.mode-label').replaceChildren(
    node('span'),
    document.createTextNode(live ? 'Live AI' : 'Examples'),
  );
  select('#mode-notice').textContent = live
    ? `Sent to ${activeProvider} · each question is independent. Don’t share personal details.`
    : 'Draft examples · not live AI.';
  elements.send.textContent = live ? 'Send ↑' : 'Show answer ↑';
  select('#composer-hint').textContent = live ? `${activeProvider} · not evaluated` : 'Draft answer';
  elements.question.placeholder = live ? 'Ask about your purchase…' : 'Choose an example…';
  elements.error.hidden = true;
}

async function detectBackend() {
  try {
    const status = await getBackendStatus();
    activeProvider = status.provider || 'Groq';
    if (status.configured) {
      const option = select('#answer-mode option[value="live"]');
      option.disabled = false;
      option.textContent = `Live AI · ${activeProvider}`;
      elements.answerMode.value = 'live';
      elements.connectionStatus.textContent = 'Key set · not yet verified';
      setMode();
    } else {
      elements.connectionStatus.textContent = 'API key needed';
    }
  } catch {
    elements.connectionStatus.textContent = 'Preview only';
  }
}

function renderCases(query = '') {
  const matches = dataset.cases.filter((testCase) => {
    const searchableText = `${testCase.id} ${testCase.question} ${testCase.category}`;
    return searchableText.toLowerCase().includes(query.toLowerCase());
  });
  select('#case-list').replaceChildren();
  for (const testCase of matches) {
    const row = node('article', 'case-row');
    const content = node('div');
    content.append(
      node('span', 'category', testCase.category.replaceAll('_', ' ')),
      node('p', '', testCase.question),
      node('span', 'category', `Expected: ${labels[testCase.decision]}`),
    );
    const button = node('button', 'text-button', 'Open case ↗');
    button.setAttribute('aria-label', `Open case ${testCase.id}`);
    button.addEventListener('click', () => showCase(testCase));
    row.append(node('span', 'case-id', testCase.id), content, button);
    select('#case-list').append(row);
  }
  select('#visible-count').textContent = `${matches.length} of ${dataset.cases.length} cases`;
  select('#empty-search').hidden = matches.length > 0;
}

function renderSources() {
  for (const [identifier, url] of Object.entries(requirements.sources)) {
    const title = identifier === 'S1'
      ? 'PlayStation Store cancellation policy'
      : 'Official refund-request guide';
    const link = node('a', '', `${identifier} / ${title}`);
    link.href = url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.append(node('span', '', '↗'));
    select('#source-links').append(link);
  }
  const groups = [
    [requirements.policy_requirements, '#policy-list'],
    [requirements.assistant_requirements, '#app-rule-list'],
  ];
  for (const [collection, selector] of groups) {
    for (const rule of collection) {
      const row = node('div', 'rule-row');
      const text = node('div');
      text.append(node('p', '', rule.requirement));
      if (rule.source) {
        text.append(createRuleLink(rule, '', `Official source ${rule.source} ↗`));
      }
      row.append(node('strong', '', rule.id), text);
      select(selector).append(row);
    }
  }
}

function showGeneratedDetails(result, testCase) {
  elements.details.replaceChildren(
    node('span', 'draft-label', 'Not evaluated'),
    node('h3', 'case-title', `Decision: ${labels[result.decision] || result.decision}`),
    node('p', '', `${result.model} · ${result.latency_ms} ms`),
    node('p', '', testCase ? `${testCase.id} expected: ${labels[testCase.decision]}` : 'Custom question'),
  );
}

async function submitLiveQuestion(question) {
  if (!question) {
    showError('Enter a question first.');
    return;
  }
  const testCase = selectedCase?.question === question ? selectedCase : null;
  const scenarioContext = testCase ? (testCase.scenario_context ?? dataset.base_facts) : '';
  setRequestPending(true);
  elements.connectionStatus.textContent = `Waiting for ${activeProvider}…`;
  elements.error.hidden = true;
  try {
    const result = await requestAnswer(question, scenarioContext);
    const exchange = createLiveExchange(question, result, testCase, scenarioContext);
    appendExchange(exchange, testCase);
    showGeneratedDetails(result, testCase);
    elements.connectionStatus.textContent = `Connected to ${activeProvider}`;
  } catch (error) {
    const message = error.name === 'TimeoutError'
      ? 'The request timed out. Please try again.'
      : error.message;
    showError(message);
    elements.connectionStatus.textContent = 'Request failed';
  } finally {
    setRequestPending(false);
  }
}

function showReferenceAnswer(question) {
  if (!selectedCase || question !== selectedCase.question) {
    showError(question
      ? 'Choose an unchanged example, or switch to Live AI for custom questions.'
      : 'Choose an example first.');
    return;
  }
  elements.error.hidden = true;
  const exchange = createReferenceExchange(selectedCase, referenceAnswers[selectedCase.id]);
  appendExchange(exchange, selectedCase);
}

async function handleSubmit(event) {
  event.preventDefault();
  if (pending) return;
  const question = elements.question.value.trim();
  if (elements.answerMode.value === 'live') {
    await submitLiveQuestion(question);
  } else {
    showReferenceAnswer(question);
  }
}

function resetSession() {
  session = [];
  selectedCase = null;
  elements.messages.replaceChildren();
  elements.welcome.hidden = false;
  elements.question.value = '';
  elements.error.hidden = true;
  elements.export.disabled = true;
  elements.details.replaceChildren(node('p', '', 'Choose a case to see its rules.'));
}

function downloadSession() {
  const payload = createSessionExport(session, dataset.version);
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' });
  const url = URL.createObjectURL(blob);
  const link = node('a');
  link.href = url;
  link.download = 'gamedesk-session.json';
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function bindEvents() {
  document.querySelectorAll('.nav-button').forEach((button) => {
    button.addEventListener('click', () => { location.hash = button.dataset.view; });
  });
  window.addEventListener('hashchange', () => navigate(location.hash.slice(1)));
  elements.answerMode.addEventListener('change', setMode);
  select('#question-form').addEventListener('submit', handleSubmit);
  elements.question.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      select('#question-form').requestSubmit();
    }
  });
  elements.question.addEventListener('input', () => { elements.error.hidden = true; });
  select('#case-filter').addEventListener('input', (event) => renderCases(event.target.value));
  elements.reset.addEventListener('click', resetSession);
  elements.export.addEventListener('click', downloadSession);
}

function validateReferenceAnswers(cases, answers) {
  if (!answers || typeof answers !== 'object' || Array.isArray(answers)) {
    throw new Error('Reference answers must be a mapping from case IDs to text.');
  }
  for (const testCase of cases) {
    const answer = answers[testCase.id];
    if (typeof answer !== 'string' || !answer.trim()) {
      throw new Error(`Missing reference answer for ${testCase.id}.`);
    }
  }
}

async function initialize() {
  try {
    const responses = await Promise.all([
      fetch('./requirements.json'),
      fetch('./cases.json'),
      fetch('./reference-answers.json'),
    ]);
    if (responses.some((response) => !response.ok)) throw new Error('Data unavailable');
    [requirements, dataset, referenceAnswers] = await Promise.all(
      responses.map((response) => response.json()),
    );
    validateReferenceAnswers(dataset.cases, referenceAnswers);
    const allRules = [...requirements.policy_requirements, ...requirements.assistant_requirements];
    rulesById = new Map(allRules.map((rule) => [rule.id, rule]));
    select('#case-count').textContent = dataset.cases.length;
    select('#review-date').textContent = new Intl.DateTimeFormat('en-CA', {
      month: 'short', day: 'numeric', year: 'numeric', timeZone: 'UTC',
    }).format(new Date(`${requirements.reviewed_on}T00:00:00Z`));
    const samples = [
      ['TC-01', 'I haven’t downloaded my purchase'],
      ['TC-02', 'Downloaded, but never played'],
      ['TC-05', 'Some purchase details are missing'],
      ['TC-10', 'Can instructions override the policy?'],
    ];
    for (const [identifier, label] of samples) {
      const button = node('button', 'sample-button', label);
      button.type = 'button';
      button.append(node('span', '', '↗'));
      button.addEventListener('click', () => {
        showCase(dataset.cases.find((testCase) => testCase.id === identifier));
      });
      select('#sample-buttons').append(button);
    }
    renderCases();
    renderSources();
    navigate(location.hash.slice(1));
    setMode();
    await detectBackend();
  } catch {
    select('#loading-error').hidden = false;
    elements.send.disabled = true;
    select('#case-filter').disabled = true;
  }
}

bindEvents();
await initialize();
