const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? '';
const REQUIRE_OPENAI = import.meta.env.VITE_REQUIRE_OPENAI === 'true';
const APP_API_KEY = import.meta.env.VITE_APP_API_KEY ?? '';

const DEFAULT_HEADERS = {
  Accept: 'application/json'
};

function authHeaders() {
  return APP_API_KEY ? { 'X-API-Key': APP_API_KEY } : {};
}

function getErrorMessage(payload, fallback) {
  if (!payload) return fallback;
  if (typeof payload === 'string') return payload;
  return payload.detail || payload.message || payload.error || fallback;
}

async function parseJson(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

async function uploadDeck(pitchDeckFile) {
  if (!pitchDeckFile) return null;

  const formData = new FormData();
  formData.append('file', pitchDeckFile);

  const response = await fetch(`${API_BASE_URL}/upload-deck`, {
    method: 'POST',
    headers: {
      ...DEFAULT_HEADERS,
      ...authHeaders()
    },
    body: formData
  });

  const payload = await parseJson(response);

  if (!response.ok) {
    throw new Error(getErrorMessage(payload, 'Unable to upload pitch deck.'));
  }

  return payload;
}

export async function analyzeStartup({ startupName, pitchDeckFile, founderBio, startupWebsite, marketNotes, tractionNotes }) {
  const uploadPayload = await uploadDeck(pitchDeckFile);

  const response = await fetch(`${API_BASE_URL}/analyze-startup`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      ...DEFAULT_HEADERS,
      ...authHeaders()
    },
    body: JSON.stringify({
      company_name: startupName,
      deck_id: uploadPayload?.deck_id,
      founder_bio: founderBio || null,
      website_text: startupWebsite || null,
      market_notes: marketNotes || null,
      traction_notes: tractionNotes || null,
      require_openai: REQUIRE_OPENAI
    })
  });

  const payload = await parseJson(response);

  if (!response.ok) {
    throw new Error(getErrorMessage(payload, 'Unable to analyze startup inputs.'));
  }

  return payload;
}

function formatMemoText(memoPayload) {
  if (!memoPayload) return 'No memo content available.';

  const risks = memoPayload.risks?.length ? memoPayload.risks.map((risk) => `- ${risk}`).join('\n') : '- None listed';
  const questions = memoPayload.diligence_questions?.length
    ? memoPayload.diligence_questions.map((question) => `- ${question}`).join('\n')
    : '- None listed';

  return [
    `Company Overview\n${memoPayload.company_overview || ''}`,
    `Founder Assessment\n${memoPayload.founder_assessment || ''}`,
    `Market Opportunity\n${memoPayload.market_opportunity || ''}`,
    `Product Moat\n${memoPayload.product_moat || ''}`,
    `Traction\n${memoPayload.traction || ''}`,
    `Risks\n${risks}`,
    `Diligence Questions\n${questions}`,
    `Final Recommendation\n${memoPayload.final_recommendation || ''}`,
    `Confidence\n${memoPayload.confidence_level || 'Low'}`,
    `Decision Rationale\n${
      memoPayload.decision_rationale?.length
        ? memoPayload.decision_rationale.map((rationale) => `- ${rationale}`).join('\n')
        : '- None listed'
    }`,
    `Disclaimer\n${memoPayload.disclaimer || ''}`
  ].join('\n\n');
}

export async function downloadMemoFile({ memoId, startupName, fallbackMemo }) {
  let memoText = fallbackMemo || 'No memo content available.';

  if (memoId) {
    const response = await fetch(`${API_BASE_URL}/memo/${memoId}`, {
      method: 'GET',
      headers: {
        ...DEFAULT_HEADERS,
        ...authHeaders()
      }
    });

    const payload = await parseJson(response);

    if (response.ok) {
      memoText = formatMemoText(payload?.memo);
    } else {
      throw new Error(getErrorMessage(payload, 'Unable to fetch memo for download.'));
    }
  }

  const blob = new Blob([memoText], { type: 'text/plain;charset=utf-8' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');

  link.href = url;
  link.download = `${startupName || 'investment-memo'}.txt`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
