import React, { useState } from 'react';
import { Outlet, useNavigate, useParams } from 'react-router-dom';
import Navbar from './Navbar';
import Sidebar from './Sidebar';
import api from '../../services/api';

export const Layout: React.FC = () => {
  const params = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [loadingDemo, setLoadingDemo] = useState(false);

  const handleDemoRun = async () => {
    try {
      setLoadingDemo(true);
      const res = await api.analyzeDemo();
      navigate(`/dashboard/${res.id}`);
    } catch (err) {
      console.error('Demo run failed:', err);
      alert('Failed to analyze demo repository. Ensure backend is running.');
    } finally {
      setLoadingDemo(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col font-sans">
      <Navbar
        currentAnalysisId={params.id}
        onDemoRun={handleDemoRun}
        loadingDemo={loadingDemo}
      />
      <div className="flex flex-1">
        <Sidebar analysisId={params.id} />
        <main className="flex-1 bg-slate-950 p-6 overflow-y-auto max-h-[calc(100vh-4rem)]">
          <Outlet />
        </main>
      </div>
    </div>
  );
};

export default Layout;
