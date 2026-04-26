import { useMemo, useState } from 'react';
import { analyzeStartup, downloadMemoFile } from './api/client';
import ErrorBanner from './components/ErrorBanner';
import Layout from './components/Layout';
import LoadingOverlay from './components/LoadingOverlay';
import MemoPanel from './components/MemoPanel';
import PanelList from './components/PanelList';
import ScoreCard from './components/ScoreCard';
import UploadForm from './components/UploadForm';

const mockData = {
  startupName: 'Aurora Ledger',
  overallScore: 82,
  recommendation: 'Strong Look',
  confidence: 'High',
  analysisMode: 'OpenAI',
  inputQuality: 'High',
  scores: {
    founder: 86,
    market: 79,
    product: 81,
    traction: 80
  },
  redFlags: [
    'Enterprise sales cycle assumptions are aggressive for current team bandwidth.',
    'Customer concentration risk: top two pilots account for most projected ARR.'
  ],
  strengths: [
    'Founder has prior fintech exit and deep regulatory experience.',
    'Clear integration moat with existing accounting workflows.',
    'Retention trend from pilot cohort is stronger than seed-stage benchmark.'
  ],
  diligenceQuestions: [
    'What is the quarter-by-quarter hiring plan for GTM?',
    'How quickly can implementation time drop below four weeks?',
    'What pricing sensitivity emerges in sub-$10M revenue customers?'
  ],
  missingEvidence: [
    'Signed annual contract values for the two largest pilots.',
    'Logo-level customer references and implementation timelines.'
  ],
  scoreRationale: [
    'Founder score is high because the team has prior fintech execution and domain-relevant leadership.',
    'Traction is promising but not yet de-risked because paid pilots are concentrated.'
  ],
  dataQuality: ['Input quality: High', 'Analysis mode: OpenAI', 'Model: gpt-4o-mini'],
  thesis:
    'Aurora Ledger is worth a partner-level second look because founder-market fit and workflow urgency are strong, but customer concentration and implementation speed need verification.',
  memo: `Investment Thesis\nAurora Ledger addresses reconciliation friction for high-growth vertical SaaS companies with embedded, compliance-first finance tooling. Early signals suggest a strong founder-market fit and above-average pilot retention.\n\nRisk View\nPrimary risk is go-to-market execution speed relative to enterprise sales cycles. Current evidence supports conviction for a monitored initial check with milestone-based follow-on criteria.\n\nRecommendation\nProceed to partner discussion with a conditional yes, subject to customer concentration mitigation and implementation velocity proof.`
};

function normalizeResult(raw) {
  if (!raw) return mockData;

  const scoreSource = raw.analyst?.scores || raw.scores || {};
  const founderScore = scoreSource.founder_score ?? scoreSource.founder ?? mockData.scores.founder / 10;
  const marketScore = scoreSource.market_score ?? scoreSource.market ?? mockData.scores.market / 10;
  const productScore = scoreSource.product_score ?? scoreSource.product ?? mockData.scores.product / 10;
  const tractionScore = scoreSource.traction_score ?? scoreSource.traction ?? mockData.scores.traction / 10;
  const toHundredPointScore = (value) => {
    const number = Number(value);
    if (!Number.isFinite(number)) return 0;
    return Math.round(number <= 10 ? number * 10 : number);
  };

  const scaledScores = {
    founder: toHundredPointScore(founderScore),
    market: toHundredPointScore(marketScore),
    product: toHundredPointScore(productScore),
    traction: toHundredPointScore(tractionScore)
  };

  const computedOverall = Math.round(
    (scaledScores.founder + scaledScores.market + scaledScores.product + scaledScores.traction) / 4
  );

  const memoObject = raw.memo;
  const recommendation = memoObject?.final_recommendation || raw.recommendation || mockData.recommendation;
  const confidence = memoObject?.confidence_level || raw.analyst?.confidence_level || raw.confidence || 'Low';
  const analysisMode = raw.source_summary?.analysis_mode || raw.analysisMode || (raw.source_summary?.used_openai ? 'openai' : 'fallback');
  const inputQualityLabel = raw.source_summary?.input_quality?.overall_quality || raw.inputQuality || 'Low';
  const formattedMemo = typeof memoObject === 'string'
    ? memoObject
    : memoObject
    ? [
        `Company Overview\n${memoObject.company_overview || ''}`,
        `Founder Assessment\n${memoObject.founder_assessment || ''}`,
        `Market Opportunity\n${memoObject.market_opportunity || ''}`,
        `Product Moat\n${memoObject.product_moat || ''}`,
        `Traction\n${memoObject.traction || ''}`,
        `Risks\n${memoObject.risks?.length ? memoObject.risks.map((risk) => `- ${risk}`).join('\n') : '- None listed'}`,
        `Diligence Questions\n${memoObject.diligence_questions?.length ? memoObject.diligence_questions.map((question) => `- ${question}`).join('\n') : '- None listed'}`,
        `Final Recommendation\n${memoObject.final_recommendation || ''}`,
        `Confidence\n${memoObject.confidence_level || raw.analyst?.confidence_level || 'Low'}`,
        `Decision Rationale\n${
          memoObject.decision_rationale?.length
            ? memoObject.decision_rationale.map((rationale) => `- ${rationale}`).join('\n')
            : '- None listed'
        }`,
        `Disclaimer\n${memoObject.disclaimer || raw.source_summary?.disclaimer || ''}`
      ].join('\n\n')
    : mockData.memo;

  const inputQuality = raw.source_summary?.input_quality;
  const dataQualityItems = [
    inputQuality?.overall_quality ? `Input quality: ${inputQuality.overall_quality}` : null,
    raw.source_summary?.analysis_mode ? `Analysis mode: ${raw.source_summary.analysis_mode}` : null,
    raw.source_summary?.model ? `Model: ${raw.source_summary.model}` : null,
    ...(inputQuality?.warnings || [])
  ].filter(Boolean);

  return {
    memoId: raw.memo_id || raw.memoId,
    startupName: raw.company_name || raw.startupName || raw.startup_name || mockData.startupName,
    overallScore: Number.isFinite(raw.overallScore) ? raw.overallScore : computedOverall,
    recommendation,
    confidence,
    analysisMode,
    inputQuality: inputQualityLabel,
    thesis:
      raw.analyst?.company_summary && memoObject?.final_recommendation
        ? `${raw.company_name || raw.startupName || 'This startup'} is a ${memoObject.final_recommendation} based on the supplied materials. Key risk checks remain around evidence quality, traction durability, and defensibility.`
        : raw.thesis || mockData.thesis,
    scores: scaledScores,
    redFlags: raw.analyst?.red_flags ?? raw.redFlags ?? raw.red_flags ?? mockData.redFlags,
    strengths: raw.analyst?.strengths ?? raw.strengths ?? mockData.strengths,
    diligenceQuestions:
      raw.skeptic?.diligence_questions ?? raw.diligenceQuestions ?? raw.diligence_questions ?? mockData.diligenceQuestions,
    missingEvidence: raw.skeptic?.missing_evidence ?? [],
    scoreRationale: raw.analyst?.score_rationale ?? [],
    dataQuality: dataQualityItems,
    memo: formattedMemo
  };
}

export default function App() {
  const [phase, setPhase] = useState('upload');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [demoMode, setDemoMode] = useState(false);

  const resultData = useMemo(() => normalizeResult(result), [result]);
  const canViewResults = Boolean(result) || demoMode;

  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  const handleAnalyze = async (inputs) => {
    setLoading(true);
    setError('');

    try {
      if (demoMode) {
        await wait(900);
        setResult(mockData);
      } else {
        const response = await analyzeStartup(inputs);
        setResult(response);
      }
      setPhase('results');
    } catch (analysisError) {
      setError(analysisError.message || 'Something went wrong while running analysis.');
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadMemo = async () => {
    setLoading(true);
    setError('');

    try {
      await downloadMemoFile({
        memoId: resultData.memoId,
        fallbackMemo: resultData.memo,
        startupName: resultData.startupName
      });
    } catch (downloadError) {
      setError(downloadError.message || 'Unable to download memo.');
    } finally {
      setLoading(false);
    }
  };

  const headerActions = phase === 'results' ? (
    <button className="secondary-button" type="button" onClick={() => setPhase('upload')}>
      Analyze Another Startup
    </button>
  ) : null;

  return (
    <Layout
      title={phase === 'upload' ? 'AI Startup Diligence' : `${resultData.startupName} — Diligence Snapshot`}
      subtitle={
        phase === 'upload'
          ? 'Upload core founder and startup inputs to generate a diligence report in minutes.'
          : 'Review scoring, risk signals, strengths, and full investment memo output.'
      }
      actions={headerActions}
      phase={phase}
      canViewResults={canViewResults}
      onNavigate={(target) => {
        if (target === 'results' && canViewResults) {
          setPhase('results');
        }
        if (target === 'upload') {
          setPhase('upload');
        }
      }}
      demoMode={demoMode}
      onToggleDemo={setDemoMode}
    >
      <ErrorBanner message={error} onDismiss={() => setError('')} />

      {phase === 'upload' ? (
        <UploadForm onSubmit={handleAnalyze} isLoading={loading} demoMode={demoMode} />
      ) : (
        <div className="dashboard-grid">
          <section className="card decision-hero">
            <div className="decision-copy">
              <p className="eyebrow">First-Pass Investment Read</p>
              <h2>{resultData.recommendation}</h2>
              <p>{resultData.thesis}</p>
            </div>
            <div className="decision-metrics" aria-label="Decision metrics">
              <div>
                <span>Score</span>
                <strong>{resultData.overallScore}</strong>
                <small>/ 100</small>
              </div>
              <div>
                <span>Confidence</span>
                <strong>{resultData.confidence}</strong>
              </div>
              <div>
                <span>Input Quality</span>
                <strong>{resultData.inputQuality}</strong>
              </div>
              <div>
                <span>Mode</span>
                <strong>{resultData.analysisMode}</strong>
              </div>
            </div>
          </section>

          <section className="score-grid">
            <ScoreCard label="Founder" value={resultData.scores.founder} />
            <ScoreCard label="Market" value={resultData.scores.market} />
            <ScoreCard label="Product" value={resultData.scores.product} />
            <ScoreCard label="Traction" value={resultData.scores.traction} />
          </section>

          <div className="panel-grid">
            <PanelList title="Red Flags" items={resultData.redFlags} variant="danger" />
            <PanelList title="Strengths" items={resultData.strengths} variant="success" />
          </div>

          <div className="panel-grid">
            <PanelList title="Data Quality" items={resultData.dataQuality} />
            <PanelList title="Score Rationale" items={resultData.scoreRationale} />
          </div>

          <PanelList title="Missing Evidence" items={resultData.missingEvidence} variant="danger" />

          <PanelList title="Diligence Questions" items={resultData.diligenceQuestions} />

          <MemoPanel memo={resultData.memo} />

          <div className="memo-actions">
            <button className="primary-button" type="button" onClick={handleDownloadMemo}>
              Download Investment Memo
            </button>
          </div>
        </div>
      )}

      {loading ? (
        <LoadingOverlay
          message={phase === 'upload' ? (demoMode ? 'Generating demo analysis...' : 'Analyzing startup data...') : 'Preparing memo download...'}
        />
      ) : null}
    </Layout>
  );
}
