function userMessage(question, testCase) {
  return {
    role: 'user',
    text: question,
    case_id: testCase?.id || null,
    provenance: 'User question',
  };
}

export function createLiveExchange(question, result, testCase, scenarioContext) {
  return [
    userMessage(question, testCase),
    {
      role: 'generated',
      text: result.answer,
      case_id: testCase?.id || null,
      provenance: 'Live hosted-model output; not evaluated',
      result,
      scenario_context: scenarioContext,
    },
  ];
}

export function createReferenceExchange(testCase, answer) {
  return [
    userMessage(testCase.question, testCase),
    {
      role: 'reference',
      text: answer,
      case_id: testCase.id,
      provenance: 'AI-drafted reference example; not model output',
    },
  ];
}

export function createSessionExport(messages, datasetVersion) {
  const containsLiveAnswers = messages.some((message) => message.role === 'generated');
  const models = messages
    .filter((message) => message.result)
    .map((message) => message.result.model);

  return {
    mode: containsLiveAnswers ? 'contains_live_model_outputs' : 'reference_only',
    models: [...new Set(models)],
    evaluation_run: false,
    review_status: 'Human review pending',
    dataset_version: datasetVersion,
    exported_at: new Date().toISOString(),
    messages,
  };
}
