import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  PieChart, Pie, Cell, ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, Legend
} from 'recharts';
import {
  ShieldAlert,
  FileCode2,
  GitCommit,
  AlertTriangle,
  Code2,
  Network,
  Cpu,
  ArrowRight,
  TrendingDown,
  TrendingUp,
  Download
} from 'lucide-react';
import api from '../services/api';
import { AnalysisDetail } from '../types';
import SeverityBadge from '../components/common/SeverityBadge';

const SEVERITY_COLORS = {
  CRITICAL: '#dc2626',
  HIGH: '#ea580c',
  MEDIUM: '#eab308',
  LOW: '#16a34a'
};

export const Dashboard: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<AnalysisDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const res = await api.getAnalysis(id);
        setData(res);
      } catch (err: any) {
        setError(err?.response?.data?.detail || 'Failed to load analysis details.');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [id]);

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Loading repository metrics...</span>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="p-8 text-center bg-slate-900 border border-slate-800 rounded-2xl max-w-xl mx-auto my-12 space-y-4">
        <AlertTriangle className="w-10 h-10 text-amber-400 mx-auto" />
        <h2 className="text-lg font-bold text-slate-200">Analysis Not Found</h2>
        <p className="text-sm text-slate-400">{error || 'Unable to retrieve repository metrics.'}</p>
        <Link to="/upload" className="inline-block bg-blue-600 text-white text-xs font-semibold px-4 py-2 rounded-lg">
          Upload or Run Demo
        </Link>
      </div>
    );
  }

  // Severity distribution data for donut chart
  const severityData = [
    { name: 'Critical', value: data.critical_issues, color: SEVERITY_COLORS.CRITICAL },
    { name: 'High', value: data.high_issues, color: SEVERITY_COLORS.HIGH },
    { name: 'Medium', value: data.medium_issues, color: SEVERITY_COLORS.MEDIUM },
    { name: 'Low', value: data.low_issues, color: SEVERITY_COLORS.LOW },
  ].filter(d => d.value > 0);

  // Top riskiest files by risk score and complexity
  const topRiskyFiles = [...data.files]
    .sort((a, b) => b.risk_score - a.risk_score || b.cyclomatic_complexity - a.cyclomatic_complexity)
    .slice(0, 5)
    .map(f => ({
      name: f.file_path.split('/').pop() || f.file_path,
      full_path: f.file_path,
      risk_score: Math.round(f.risk_score * 100),
      complexity: Math.round(f.cyclomatic_complexity),
      loc: f.loc
    }));

  // Categories distribution
  const categoryCounts: Record<string, number> = {};
  data.findings.forEach(f => {
    categoryCounts[f.category] = (categoryCounts[f.category] || 0) + 1;
  });
  const categoryData = Object.entries(categoryCounts).map(([cat, count]) => ({
    category: cat.replace('_', ' ').toUpperCase(),
    count
  }));

  const healthColor = data.health_score >= 80 ? 'text-emerald-400' : data.health_score >= 50 ? 'text-amber-400' : 'text-red-400';
  const healthBorder = data.health_score >= 80 ? 'border-emerald-500/40' : data.health_score >= 50 ? 'border-amber-500/40' : 'border-red-500/40';

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header Banner */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-sm">
        <div className="space-y-1">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
              {data.repository_name}
            </h1>
            <span className="text-xs bg-slate-800 text-slate-400 font-mono px-2 py-0.5 rounded border border-slate-700">
              {new Date(data.created_at).toLocaleDateString()} {new Date(data.created_at).toLocaleTimeString()}
            </span>
          </div>
          <p className="text-xs text-slate-400">
            Analysis ID: <span className="font-mono text-slate-500">{data.id}</span> | Status: <span className="text-emerald-400 font-semibold">{data.status}</span>
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link
            to={`/code/${data.id}`}
            className="flex items-center gap-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold px-3.5 py-2 rounded-lg transition-colors"
          >
            <Code2 className="w-3.5 h-3.5" />
            <span>Open Code Explorer</span>
          </Link>
          <a
            href={api.getPdfReportUrl(data.id)}
            download
            className="flex items-center gap-1.5 bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium px-3.5 py-2 rounded-lg border border-slate-700 transition-colors"
          >
            <Download className="w-3.5 h-3.5" />
            <span>PDF Report</span>
          </a>
        </div>
      </div>

      {/* Primary KPI Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Overall Health Score Card */}
        <div className={`bg-slate-900 border ${healthBorder} rounded-2xl p-5 relative overflow-hidden flex flex-col justify-between`}>
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Project Health Score
            </span>
            <div className={`text-4xl font-extrabold ${healthColor} mt-2`}>
              {data.health_score}<span className="text-lg font-normal text-slate-500">/100</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-400 mt-3 pt-3 border-t border-slate-800">
            {data.health_score >= 80 ? 'Robust & Maintainable' : data.health_score >= 50 ? 'Moderate Technical Debt' : 'Severe Critical Risks'}
          </div>
        </div>

        {/* Volume Metrics */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Volume & Scope
            </span>
            <div className="text-3xl font-bold text-slate-100 mt-2">
              {data.total_loc.toLocaleString()} <span className="text-xs font-normal text-slate-400">LOC</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-400 mt-3 pt-3 border-t border-slate-800 flex justify-between">
            <span>Analyzed Files: <b>{data.total_files}</b></span>
            <span>Avg LOC/File: <b>{Math.round(data.total_loc / Math.max(data.total_files, 1))}</b></span>
          </div>
        </div>

        {/* Complexity Metrics */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Average Complexity
            </span>
            <div className="text-3xl font-bold text-slate-100 mt-2">
              {data.avg_complexity} <span className="text-xs font-normal text-slate-400">McCabe</span>
            </div>
          </div>
          <div className="text-[11px] text-slate-400 mt-3 pt-3 border-t border-slate-800 flex justify-between">
            <span>Peak Complexity: <b>{data.max_complexity}</b></span>
            <span>Avg MI: <b>{data.avg_maintainability_index}</b></span>
          </div>
        </div>

        {/* ML Risk Summary Card */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 flex flex-col justify-between">
          <div>
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center justify-between">
              <span>ML Defect-Risk Tier</span>
              <Cpu className="w-3.5 h-3.5 text-blue-400" />
            </span>
            <div className="mt-2">
              <SeverityBadge severity={data.overall_predicted_risk} size="lg" />
            </div>
          </div>
          <div className="text-[11px] text-slate-400 mt-3 pt-3 border-t border-slate-800">
            Model: <span className="font-mono text-slate-300">{data.ml_model_used}</span>
          </div>
        </div>
      </div>

      {/* Issues Breakdown Bar */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
        <div className="bg-red-950/30 border border-red-900/40 rounded-xl p-3 flex items-center justify-between">
          <span className="text-xs font-semibold text-red-400">Critical Issues</span>
          <span className="text-xl font-bold text-red-300">{data.critical_issues}</span>
        </div>
        <div className="bg-orange-950/30 border border-orange-900/40 rounded-xl p-3 flex items-center justify-between">
          <span className="text-xs font-semibold text-orange-400">High Issues</span>
          <span className="text-xl font-bold text-orange-300">{data.high_issues}</span>
        </div>
        <div className="bg-amber-950/30 border border-amber-900/40 rounded-xl p-3 flex items-center justify-between">
          <span className="text-xs font-semibold text-amber-400">Medium Issues</span>
          <span className="text-xl font-bold text-amber-300">{data.medium_issues}</span>
        </div>
        <div className="bg-emerald-950/30 border border-emerald-900/40 rounded-xl p-3 flex items-center justify-between">
          <span className="text-xs font-semibold text-emerald-400">Low Issues</span>
          <span className="text-xl font-bold text-emerald-300">{data.low_issues}</span>
        </div>
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Severity Donut Chart */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-200">Issue Severity Distribution</h3>
            <span className="text-xs text-slate-400 font-mono">
              Total: {data.findings.length} findings
            </span>
          </div>

          <div className="h-64 flex items-center justify-center">
            {severityData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={severityData}
                    cx="50%"
                    cy="50%"
                    innerRadius={60}
                    outerRadius={90}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {severityData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }} />
                  <Legend verticalAlign="bottom" height={36} />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <div className="text-xs text-slate-500">No static findings to display</div>
            )}
          </div>
        </div>

        {/* Top Riskiest Files Chart */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-slate-200">Top Riskiest Files (ML Defect-Risk %)</h3>
            <Link to={`/code/${data.id}`} className="text-xs text-blue-400 hover:underline flex items-center gap-1">
              <span>View All Files</span>
              <ArrowRight className="w-3 h-3" />
            </Link>
          </div>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={topRiskyFiles} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <XAxis dataKey="name" stroke="#64748b" fontSize={11} angle={-15} textAnchor="end" />
                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                  formatter={(val: any) => [`${val}%`, 'Predicted Defect Risk']}
                />
                <Bar dataKey="risk_score" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Secondary Row: Code Smell Categories & SHAP Explainability Snapshot */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Code Smells breakdown */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-3 lg:col-span-1">
          <h3 className="text-sm font-semibold text-slate-200">Finding Categories</h3>
          <div className="space-y-2.5 pt-2">
            {categoryData.map(c => (
              <div key={c.category} className="flex items-center justify-between text-xs">
                <span className="text-slate-300 font-medium">{c.category}</span>
                <span className="font-mono bg-slate-800 text-slate-300 px-2 py-0.5 rounded border border-slate-700">
                  {c.count}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Explainable AI / SHAP Snapshot */}
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-3 lg:col-span-2">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Cpu className="w-4 h-4 text-blue-400" />
              <h3 className="text-sm font-semibold text-slate-200">Explainable AI (SHAP Insights)</h3>
            </div>
            <span className="text-xs text-slate-400">TreeExplainer Attribution</span>
          </div>

          <p className="text-xs text-slate-400 leading-relaxed">
            CodeLens translates 18 dimensional code metrics into human-interpretable risk drivers.
            Below are top identified architectural drivers elevating predicted defect probability across the repository:
          </p>

          <div className="space-y-2 pt-2">
            {data.risk_predictions.slice(0, 3).map(rp => {
              const shap = rp.shap_explanation;
              const topPos = shap?.top_positive?.[0];
              return (
                <div key={rp.file_path} className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl text-xs space-y-1">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-slate-200">{rp.file_path}</span>
                    <SeverityBadge severity={rp.risk_category} size="sm" />
                  </div>
                  <div className="text-slate-400 text-[11px]">
                    {topPos?.explanation || shap?.summary_text || 'Standard parameter distribution'}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
