import React from 'react';
import { NavLink, useParams } from 'react-router-dom';
import {
  LayoutDashboard,
  Code2,
  AlertTriangle,
  GitFork,
  Network,
  History,
  FileDown,
  Cpu,
  UploadCloud
} from 'lucide-react';

interface SidebarProps {
  analysisId?: string;
}

export const Sidebar: React.FC<SidebarProps> = ({ analysisId: propId }) => {
  const params = useParams<{ id: string }>();
  const id = propId || params.id;

  const navItems = [
    {
      label: 'Health Dashboard',
      icon: LayoutDashboard,
      to: id ? `/dashboard/${id}` : '/dashboard',
      disabled: !id,
    },
    {
      label: 'Code Explorer',
      icon: Code2,
      to: id ? `/code/${id}` : '/code',
      disabled: !id,
    },
    {
      label: 'Findings & Smells',
      icon: AlertTriangle,
      to: id ? `/findings/${id}` : '/findings',
      disabled: !id,
    },
    {
      label: 'Failure Analysis',
      icon: GitFork,
      to: id ? `/failure/${id}` : '/failure',
      disabled: !id,
    },
    {
      label: 'Architecture Advisor',
      icon: Network,
      to: id ? `/architecture/${id}` : '/architecture',
      disabled: !id,
    },
    {
      label: 'Export Reports',
      icon: FileDown,
      to: id ? `/report/${id}` : '/report',
      disabled: !id,
    },
  ];

  const systemItems = [
    {
      label: 'Upload New Project',
      icon: UploadCloud,
      to: '/upload',
    },
    {
      label: 'Analysis History',
      icon: History,
      to: '/history',
    },
    {
      label: 'ML Model & Dataset',
      icon: Cpu,
      to: '/model',
    },
  ];

  return (
    <aside className="w-64 border-r border-slate-800 bg-slate-900/60 flex flex-col justify-between p-4 shrink-0 min-h-[calc(100vh-4rem)]">
      <div className="space-y-6">
        <div>
          <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider px-3 mb-2">
            Repository Analysis
          </div>
          <nav className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              if (item.disabled) {
                return (
                  <div
                    key={item.label}
                    className="flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium text-slate-600 cursor-not-allowed select-none"
                    title="Run or select an analysis to unlock"
                  >
                    <Icon className="w-4 h-4" />
                    <span>{item.label}</span>
                  </div>
                );
              }
              return (
                <NavLink
                  key={item.label}
                  to={item.to}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                      isActive
                        ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                    }`
                  }
                >
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>

        <div>
          <div className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider px-3 mb-2">
            Platform & Governance
          </div>
          <nav className="space-y-1">
            {systemItems.map((item) => {
              const Icon = item.icon;
              return (
                <NavLink
                  key={item.label}
                  to={item.to}
                  className={({ isActive }) =>
                    `flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-medium transition-colors ${
                      isActive
                        ? 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
                        : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                    }`
                  }
                >
                  <Icon className="w-4 h-4" />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
          </nav>
        </div>
      </div>

      <div className="p-3 bg-slate-800/40 rounded-lg border border-slate-800 text-[11px] text-slate-400 space-y-1">
        <div className="font-semibold text-slate-300">Academic Context</div>
        <div className="text-[10px] text-slate-400 leading-tight">
          Static AST Metrics + ML Risk Prediction + SHAP Explainability + Scalability Simulation.
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
