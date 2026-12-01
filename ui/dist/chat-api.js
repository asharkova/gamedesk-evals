export async function getBackendStatus() {
  const response = await fetch('/api/status', {
    signal: AbortSignal.timeout(4000),
  });
  const contentType = response.headers.get('content-type');
  if (!response.ok || !contentType?.includes('application/json')) {
    throw new Error('No backend');
  }
  return response.json();
}

export async function requestAnswer(question, scenarioContext) {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    signal: AbortSignal.timeout(55000),
    body: JSON.stringify({ question, scenario_context: scenarioContext }),
  });
  const result = await response.json();
  if (!response.ok) {
    throw new Error(result.error || 'The model request failed.');
  }
  return result;
}
