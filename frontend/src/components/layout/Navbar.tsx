import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ShieldAlert, Play, RefreshCw, Cpu, BookOpen } from 'lucide-react';
import api from '../../services/api';

interface NavbarProps {
  currentAnalysisId?: string;
  onDemoRun?: () => void;
  loadingDemo?: boolean;
}

export const Navbar: React.FC<NavbarProps> = ({ currentAnalysisId, onDemoRun, loadingDemo }) => {
  const navigate = useNavigate();

  const handleDemoClick = async () => {
    if (onDemoRun) {
      onDemoRun();
    } else {
      try {
        const res = await api.analyzeDemo();
        navigate(`/dashboard/${res.id}`);
      } catch (err) {
        console.error("Failed to run demo:", err);
      }
    }
  };

  return (
    <header className="h-16 border-b border-slate-800 bg-slate-900/80 backdrop-blur-md px-6 flex items-center justify-between sticky top-0 z-50">
      <div className="flex items-center gap-3">
        <Link to="/" className="flex items-center gap-2.5 group">
          <div className="w-9 h-9 rounded-lg bg-blue-600/20 border border-blue-500/30 flex items-center justify-center text-blue-400 group-hover:bg-blue-600/30 transition-colors">
            <ShieldAlert className="w-5 h-5 text-blue-400" />
          </div>
          <div>
            <div className="font-bold text-lg text-slate-100 tracking-tight flex items-center gap-1.5">
              CodeLens
              <span className="text-xs bg-blue-500/20 text-blue-400 font-mono px-1.5 py-0.5 rounded border border-blue-500/30">
                v1.0
              </span>
            </div>
            <div className="text-[10px] text-slate-400 -mt-1 font-medium tracking-wide">
              Code Quality & Scalability Advisor
            </div>
          </div>
        </Link>
      </div>

      <div className="flex items-center gap-3">
        <button
          onClick={handleDemoClick}
          disabled={loadingDemo}
          className="flex items-center gap-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-xs font-semibold px-3.5 py-2 rounded-lg transition-colors shadow-sm shadow-blue-600/30"
          title="Run analysis on pre-packaged E-Commerce Service demo repository"
        >
          {loadingDemo ? (
            <RefreshCw className="w-3.5 h-3.5 animate-spin" />
          ) : (
            <Play className="w-3.5 h-3.5 fill-current" />
          )}
          <span>{loadingDemo ? 'Analyzing Demo...' : 'Analyze Demo Repo'}</span>
        </button>

        <Link
          to="/upload"
          className="text-xs font-medium text-slate-300 hover:text-white bg-slate-800 hover:bg-slate-700/80 px-3.5 py-2 rounded-lg border border-slate-700 transition-colors"
        >
          Upload Project
        </Link>
      </div>
    </header>
  );
};

export default Navbar;
