import React, { useState, useEffect, useRef } from 'react';

function App() {
  const [task, setTask] = useState('');
  const [repo, setRepo] = useState('username/repo');
  const [loading, setLoading] = useState(false);
  const [logs, setLogs] = useState<string[]>([]);
  const [activeTab, setActiveTab] = useState('Agent Activity');
  const terminalEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    terminalEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [logs]);

  const handleExecute = async () => {
    setLoading(true);
    setLogs(prev => [...prev, `[SYSTEM] Initializing Antigravity-Dev Environment...`, `[SYSTEM] Cloning ${repo}...`]);

    try {
      const response = await fetch('http://localhost:8000/execute', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task, github_repo: repo }),
      });

      const data = await response.json();

      if (data.status === 'success') {
        setLogs(prev => [...prev, `[SUCCESS] Task complete. PR generated at: ${data.pr_url}`]);
      } else {
        setLogs(prev => [...prev, `[ERROR] ${data.detail || 'Internal Agent Failure'}`]);
      }
    } catch (err) {
      setLogs(prev => [...prev, `[CRITICAL] Could not connect to Agent Backend.`]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="ide-container">
      {/* Activity Bar */}
      <div className="activity-bar">
        <div className="activity-icon active">🤖</div>
        <div className="activity-icon">📂</div>
        <div className="activity-icon">🔍</div>
        <div className="activity-icon">⚙️</div>
      </div>

      {/* Sidebar */}
      <div className="side-panel">
        <div className="panel-header">Agent Controls</div>
        <div className="panel-content">
          <div style={{ marginBottom: '20px' }}>
            <label style={{ fontSize: '11px', color: '#888', display: 'block', marginBottom: '4px' }}>REPOSITORY TARGET</label>
            <input
              className="ide-input"
              value={repo}
              onChange={(e) => setRepo(e.target.value)}
            />
          </div>

          <div style={{ marginBottom: '20px' }}>
            <label style={{ fontSize: '11px', color: '#888', display: 'block', marginBottom: '4px' }}>TASK INSTRUCTIONS</label>
            <textarea
              className="ide-input"
              rows={8}
              style={{ resize: 'none' }}
              value={task}
              onChange={(e) => setTask(e.target.value)}
              placeholder="e.g., Build a FastAPI model for user authentication..."
            />
          </div>

          <button className="ide-btn" onClick={handleExecute} disabled={loading}>
            {loading ? 'RUNNING AGENT...' : 'EXECUTE MISSION'}
          </button>

          <div style={{ marginTop: '24px', padding: '12px', background: '#111', borderRadius: '4px', border: '1px solid #222' }}>
            <div style={{ fontSize: '10px', color: '#555' }}>CURRENT STATE</div>
            <div style={{ display: 'flex', alignItems: 'center', marginTop: '4px' }}>
              <div style={{ width: '8px', height: '8px', borderRadius: '50%', background: loading ? '#00e5ff' : '#444', marginRight: '8px', boxShadow: loading ? '0 0 8px #00e5ff' : 'none' }}></div>
              <span style={{ fontSize: '12px', color: loading ? '#00e5ff' : '#888' }}>
                {loading ? 'Processing State Graph' : 'Stationary'}
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="main-view">
        <div className="tab-bar">
          <div className={`tab ${activeTab === 'Agent Activity' ? 'active' : ''}`}>
            <span>Agent Activity</span>
          </div>
          <div className="tab">
            <span>Graph Visualizer</span>
          </div>
        </div>

        <div className="workspace">
          <div className="code-area">
            {logs.length === 0 ? (
              <div style={{ height: '100%', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: 0.3 }}>
                <div style={{ fontSize: '4rem', marginBottom: '20px' }}>⚡</div>
                <div style={{ fontSize: '18px', letterSpacing: '2px' }}>AWAITING COMMANDS</div>
              </div>
            ) : (
              <div style={{ maxWidth: '800px' }}>
                <h2 style={{ color: '#00e5ff', fontSize: '16px', fontWeight: 600 }}>Active Mission Log</h2>
                <div style={{ marginTop: '20px' }}>
                  {logs.map((log, i) => (
                    <div key={i} style={{ marginBottom: '12px', display: 'flex' }}>
                      <span style={{ color: '#444', marginRight: '16px', fontSize: '12px' }}>[{i.toString().padStart(2, '0')}]</span>
                      <span style={{ color: log.includes('SUCCESS') ? '#00e676' : log.includes('ERROR') ? '#ff3d00' : '#e0e0e0' }}>
                        {log}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Bottom Terminal */}
          <div className="terminal-panel">
            <div className="terminal-header">
              <span style={{ color: '#fff', borderBottom: '1px solid var(--accent)', paddingBottom: '10px' }}>TERMINAL</span>
              <span style={{ color: '#555' }}>OUTPUT</span>
              <span style={{ color: '#555' }}>DEBUG</span>
            </div>
            <div className="terminal-content">
              <div style={{ color: '#555', marginBottom: '8px' }}>🚀 Initializing Antigravity Terminal v2.0...</div>
              {logs.filter(l => l.includes('[SYSTEM]') || l.includes('[PR]')).map((log, i) => (
                <div key={i} style={{ marginBottom: '4px' }}>
                  <span style={{ color: '#00e676' }}>➜</span> {log}
                </div>
              ))}
              <div ref={terminalEndRef} />
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
