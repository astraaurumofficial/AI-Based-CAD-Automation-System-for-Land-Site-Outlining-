import React, { useState, useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { sitesApi } from '../services/api';
import { 
  Upload, FileCheck, AlertTriangle, MessageSquare, Download, 
  ChevronLeft, Info, CheckCircle2, Clock, XCircle, Loader2 
} from 'lucide-react';

const SiteDetail = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [site, setSite] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [answers, setAnswers] = useState({});
  const [chatMessage, setChatMessage] = useState('');
  const [chatHistory, setChatHistory] = useState([]);
  const [isChatting, setIsChatting] = useState(false);
  const fileInputRef = useRef();
  const chatEndRef = useRef(null);

  // Pick the latest job data
  const latestJob = site?.jobs?.length > 0 
    ? [...site.jobs].sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0] 
    : null;

  const handleClarify = async () => {
    try {
      await sitesApi.submitClarification(id, answers);
      setAnswers({});
      fetchSite();
    } catch (err) {
      alert("Failed to submit clarification");
    }
  };

  useEffect(() => {
    fetchSite();
    const interval = setInterval(() => {
      if (site && (site.status === 'processing' || site.status === 'pending')) {
        fetchSite();
      }
    }, 3000);
    return () => clearInterval(interval);
  }, [id, site?.status]);

  const fetchSite = async () => {
    try {
      const response = await sitesApi.get(id);
      setSite(response.data);
      
      // Load initial chat history from the latest job if it exists
      const latest = response.data?.jobs?.length > 0 
        ? [...response.data.jobs].sort((a, b) => new Date(b.created_at) - new Date(a.created_at))[0] 
        : null;
      if (latest?.conversation_history) {
        setChatHistory(latest.conversation_history);
      }
    } catch (err) {
      console.error('Failed to fetch site', err);
    } finally {
      setLoading(false);
    }
  };

  const handleSendMessage = async (e) => {
    if (e) e.preventDefault();
    if (!chatMessage.trim() || isChatting) return;

    const userMsg = chatMessage.trim();
    setChatMessage('');
    setChatHistory(prev => [...prev, { role: 'user', content: userMsg }]);
    setIsChatting(true);

    try {
      const response = await sitesApi.chat(id, userMsg);
      setChatHistory(prev => [...prev, { role: 'assistant', content: response.data.response }]);
    } catch (err) {
      setChatHistory(prev => [...prev, { role: 'assistant', content: "Sorry, I'm having trouble connecting right now." }]);
    } finally {
      setIsChatting(false);
    }
  };

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [chatHistory, isChatting]);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;
    
    setUploading(true);
    try {
      await sitesApi.uploadSketch(id, file);
      fetchSite();
    } catch (err) {
      alert('Upload failed');
    } finally {
      setUploading(false);
    }
  };

  if (loading || !site) return <div className="page-loading">Loading project details...</div>;

  return (
    <div className="site-detail-page">
      <div className="detail-layout">
        <div className="detail-main">
          <header className="detail-header">
            <button className="back-btn" onClick={() => navigate('/')}>
              <ChevronLeft size={20} />
            </button>
            <div className="header-info">
              <h1>{site.name}</h1>
              <div className="meta-row">
                <span className="meta-item"><Info size={14} /> ID: {site.id.substring(0, 8)}</span>
                <span className="meta-item">{site.district}, {site.taluk}</span>
              </div>
            </div>
            {/* Status with Progress */}
            <div className="status-container">
              {site.status === 'pending' && (
                <div className="status-progress-box">
                  <span className="status-loader"><Clock className="spin" size={14} /> Initializing AI...</span>
                  <div className="progress-bar-bg">
                    <div className="progress-bar-fill animate-pulse" style={{ width: '10%' }}></div>
                  </div>
                </div>
              )}
              {site.status === 'processing' && (
                <div className="status-progress-box">
                  <span className="status-loader"><Clock className="spin" size={14} /> {latestJob?.status?.replace('_', ' ') || 'analysing'}...</span>
                  <div className="progress-bar-bg">
                    <div className="progress-bar-fill" style={{ width: `${latestJob?.progress_percent || 0}%` }}></div>
                  </div>
                </div>
              )}
              {site.status === 'completed' && <span className="status-success"><CheckCircle2 size={14} /> Generation Successful</span>}
              {site.status === 'needs_clarification' && <span className="status-warning"><MessageSquare size={14} /> Clarification Needed</span>}
              {site.status === 'failed' && <span className="status-error"><XCircle size={14} /> Processing Failed</span>}
            </div>
          </header>

          <section className="detail-grid">
            {/* Upload Area */}
            {!site.sketch_file_path && (
              <div className="upload-section card glass">
                <div className="upload-prompt" onClick={() => fileInputRef.current.click()}>
                  <div className="upload-icon-box">
                    <Upload size={32} />
                  </div>
                  <h3>Upload Site Sketch</h3>
                  <p>Drag and drop or click to browse (JPG, PNG, PDF)</p>
                  <input 
                    type="file" 
                    ref={fileInputRef} 
                    hidden 
                    onChange={handleFileUpload}
                    accept=".jpg,.jpeg,.png,.pdf"
                  />
                  {uploading && <div className="upload-overlay glass"><Loader2 className="spin" /> Uploading...</div>}
                </div>
              </div>
            )}

            {/* Sketch Preview */}
            {site.sketch_file_path && (
              <div className="preview-card card glass">
                <div className="card-label">Original Sketch Output</div>
                <div className="preview-placeholder">
                  <FileCheck size={48} />
                  <p>{site.sketch_original_filename}</p>
                  <button className="btn-ghost" onClick={() => fileInputRef.current.click()}>Change File</button>
                  <input 
                    type="file" 
                    ref={fileInputRef} 
                    hidden 
                    onChange={handleFileUpload}
                  />
                </div>
              </div>
            )}

            {/* Results Area — show downloads whenever files are ready (even with violations) */}
            {(site.status === 'completed' || site.status === 'needs_clarification') && latestJob?.output_dxf_path && (
              <div className="results-card card glass animate-fade-in">
                <h3>
                  CAD Generation Results
                  {site.status === 'needs_clarification' && (
                    <span style={{fontSize: '0.75rem', color: 'var(--warning-color)', marginLeft: '1rem', fontWeight: 400}}>
                      ⚠ Draft — Review violations before use
                    </span>
                  )}
                </h3>
                <div className="download-grid">
                  <a href={`http://localhost:8000/outputs/${id}.dwg`} download className="download-item">
                    <div className="file-icon dwg">DWG</div>
                    <div className="file-info">
                      <span>{site.name}_blueprint.dwg</span>
                      <small>AutoCAD Drawing File</small>
                    </div>
                    <Download size={18} />
                  </a>
                  <a href={`http://localhost:8000/outputs/${id}.pdf`} download className="download-item">
                    <div className="file-icon pdf">PDF</div>
                    <div className="file-info">
                      <span>{site.name}_report.pdf</span>
                      <small>Portable Document Format</small>
                    </div>
                    <Download size={18} />
                  </a>
                  <a href={`http://localhost:8000/outputs/${id}.step`} download className="download-item">
                    <div className="file-icon step">3D</div>
                    <div className="file-info">
                      <span>{site.name}_model.step</span>
                      <small>FreeCAD 3D Model</small>
                    </div>
                    <Download size={18} />
                  </a>
                </div>
              </div>
            )}

            {/* Violation Alerts & Clarification Form */}
            {site.status === 'needs_clarification' && (
              <div className="alerts-card card glass animate-fade-in">
                <h3 className="warning-text"><AlertTriangle size={18} /> Review Required</h3>
                <div className="alerts-list">
                  {latestJob?.constraint_violations?.map((v, i) => (
                    <div key={i} className="alert-item">
                      <b>{v.type.replace('_', ' ').toUpperCase()}:</b> {v.message}
                    </div>
                  ))}
                  
                  {latestJob?.clarification_questions?.length > 0 && (
                    <div className="clarification-form-box">
                      <p className="form-intro">The AI requires the following information to proceed:</p>
                      {latestJob.clarification_questions.map((q, i) => (
                        <div key={i} className="form-group">
                          <label>{q}</label>
                          <input 
                            type="text" 
                            placeholder="Your answer..."
                            onChange={(e) => {
                              setAnswers(prev => ({ ...prev, [q]: e.target.value }));
                            }}
                          />
                        </div>
                      ))}
                      <button 
                        className="btn-primary" 
                        onClick={handleClarify}
                        disabled={Object.keys(answers).length < latestJob.clarification_questions.length}
                      >
                        Submit Clarification & Resume
                      </button>
                    </div>
                  )}
                </div>
              </div>
            )}

            {/* Error Report */}
            {site.status === 'failed' && (
              <div className="error-report-card card glass animate-fade-in">
                <h3 className="error-text"><XCircle size={18} /> Processing Error</h3>
                <div className="error-content">
                  <p>The system encountered a technical issue during processing:</p>
                  <pre className="error-log">{latestJob?.error_message || "Unknown error occurred. Please check server logs."}</pre>
                  <button 
                    className="btn-primary" 
                    onClick={async () => {
                      try {
                        await sitesApi.reprocess(id);
                        fetchSite();
                      } catch (err) {
                        alert("Reprocess failed");
                      }
                    }}
                  >
                    Re-process with Updated AI
                  </button>
                </div>
              </div>
            )}
          </section>
        </div>

        {/* Chat Sidebar */}
        <aside className="detail-sidebar glass">
          <div className="sidebar-header">
            <MessageSquare size={18} />
            <h3>AI Assistant</h3>
          </div>
          <div className="chat-container">
            {/* Welcome Message */}
            <div className="chat-message bot">
              <div className="msg-avatar">AI</div>
              <div className="msg-content">
                {site.status === 'pending' || site.status === 'processing' 
                  ? "I'm currently analyzing your sketch. This usually takes less than 60 seconds."
                  : site.status === 'needs_clarification'
                  ? "I've encountered some ambiguity in the sketch. Please check the 'Clarification Needed' section."
                  : "How can I help you with the CAD results today?"}
              </div>
            </div>

            {/* History Messages */}
            {chatHistory.map((msg, i) => (
              <div key={i} className={`chat-message ${msg.role === 'user' ? 'user' : 'bot'}`}>
                <div className="msg-avatar">{msg.role === 'user' ? 'U' : 'AI'}</div>
                <div className="msg-content">{msg.content}</div>
              </div>
            ))}

            {isChatting && (
              <div className="chat-message bot">
                <div className="msg-avatar">AI</div>
                <div className="msg-content thinking">
                  <span className="dot">.</span><span className="dot">.</span><span className="dot">.</span>
                </div>
              </div>
            )}
            <div ref={chatEndRef} />
          </div>
          <form className="chat-input-area" onSubmit={handleSendMessage}>
            <input 
              type="text" 
              placeholder="Type a message..." 
              value={chatMessage}
              onChange={(e) => setChatMessage(e.target.value)}
              disabled={isChatting}
            />
            <button type="submit" hidden></button>
          </form>
        </aside>
      </div>
    </div>
  );
};

export default SiteDetail;
