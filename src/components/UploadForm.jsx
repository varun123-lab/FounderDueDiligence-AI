import { useState } from 'react';

const initialValues = {
  startupName: '',
  pitchDeckFile: null,
  founderBio: '',
  startupWebsite: '',
  marketNotes: '',
  tractionNotes: ''
};

const sampleValues = {
  startupName: 'NimbusFlow AI',
  founderBio:
    'Ex-Stripe product lead and former AWS ML engineer with 10+ years in fintech infrastructure. Built and sold a prior B2B workflow startup to a public SaaS company in 2021.',
  startupWebsite:
    'NimbusFlow AI automates reconciliation, close management, and audit preparation for mid-market finance teams. The product connects to ERP, bank, and payment systems, flags exceptions, and gives controllers workflow visibility.',
  marketNotes:
    'Focused on mid-market finance teams automating reconciliation and close workflows. TAM estimated at $11B globally. ICP shows high willingness to pay for reduced close cycles and audit-ready compliance workflows.',
  tractionNotes:
    'Three paid pilots at finance teams with 50-300 employees. Early users report close-cycle time dropping from 10 days to 6 days. Pipeline includes 12 qualified opportunities, but retention data is still early.'
};

export default function UploadForm({ onSubmit, isLoading, demoMode }) {
  const [values, setValues] = useState(initialValues);

  const handleChange = (event) => {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0] ?? null;
    setValues((current) => ({ ...current, pitchDeckFile: file }));
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    onSubmit(values);
  };

  const handleLoadSample = () => {
    setValues((current) => ({
      ...current,
      ...sampleValues
    }));
  };

  return (
    <section className="card upload-card">
      <div className="upload-header">
        <div>
          <h2>Founder Diligence Analysis</h2>
          <p className="supporting-text">
            Upload startup materials to generate a comprehensive AI-powered diligence snapshot. Includes founder assessment, market analysis, 
            and investment recommendation.
          </p>
        </div>
      </div>
      {demoMode ? (
        <p className="demo-hint">
          Demo mode is ready for judging. Click Load Sample Startup, then Generate Demo Analysis for the fastest walkthrough.
        </p>
      ) : null}

      <div className="upload-actions">
        <button className="secondary-button" type="button" onClick={handleLoadSample} disabled={isLoading}>
          📋 Load Sample Startup
        </button>
      </div>

      <form className="upload-form" onSubmit={handleSubmit}>
        <div className="input-group">
          <label htmlFor="startupName">Startup Name</label>
          <input
            id="startupName"
            name="startupName"
            type="text"
            placeholder="Acme AI"
            value={values.startupName}
            onChange={handleChange}
            required
          />
        </div>

        <div className="input-group">
          <label htmlFor="pitchDeck">Pitch Deck PDF</label>
          <input id="pitchDeck" type="file" accept="application/pdf" onChange={handleFileChange} required={!demoMode} />
        </div>

        <div className="input-group">
          <label htmlFor="founderBio">Founder Bio</label>
          <textarea
            id="founderBio"
            name="founderBio"
            rows={4}
            placeholder="Summarize founder background, prior exits, and domain expertise"
            value={values.founderBio}
            onChange={handleChange}
            required
          />
        </div>

        <div className="input-group">
          <label htmlFor="startupWebsite">Website / Product Text</label>
          <textarea
            id="startupWebsite"
            name="startupWebsite"
            rows={5}
            placeholder="Paste website copy, product description, ICP, pricing, and positioning. A URL alone is not enough for accurate analysis."
            value={values.startupWebsite}
            onChange={handleChange}
            required
          />
        </div>

        <div className="input-group">
          <label htmlFor="marketNotes">Market Notes</label>
          <textarea
            id="marketNotes"
            name="marketNotes"
            rows={5}
            placeholder="Add TAM/SAM/SOM, market timing, competitive landscape, and demand signals"
            value={values.marketNotes}
            onChange={handleChange}
            required
          />
        </div>

        <div className="input-group">
          <label htmlFor="tractionNotes">Traction Notes</label>
          <textarea
            id="tractionNotes"
            name="tractionNotes"
            rows={5}
            placeholder="Add revenue, customer count, pilots, pipeline, retention, usage, CAC/payback, sales cycle, or customer references"
            value={values.tractionNotes}
            onChange={handleChange}
            required
          />
        </div>

        <button className="primary-button" type="submit" disabled={isLoading}>
          {isLoading ? 'Running AI Analysis...' : demoMode ? 'Generate Demo Analysis' : 'Analyze Startup'}
        </button>
      </form>
    </section>
  );
}
