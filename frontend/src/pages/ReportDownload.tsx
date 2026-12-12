import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { FileDown, FileText, CheckCircle2, ShieldAlert, ArrowLeft, Info } from 'lucide-react';
import api from '../services/api';
import { AnalysisDetail } from '../types';

export const ReportDownload: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [data, setData] = useState<AnalysisDetail | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const res = await api.getAnalysis(id);
        setData(res);
      } catch (err) {
        console.error('Failed to load analysis:', err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [id]);

  if (loading || !data) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Preparing report summaries...</span>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6 pb-12">
      <div className="flex items-center justify-between">
        <Link to={`/dashboard/${id}`} className="text-xs text-slate-400 hover:text-slate-200 flex items-center gap-1">
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Dashboard</span>
        </Link>
      </div>

      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 space-y-6 shadow-xl">
        <div className="space-y-2 text-center max-w-xl mx-auto">
          <div className="w-12 h-12 rounded-2xl bg-blue-600/10 border border-blue-500/30 flex items-center justify-center text-blue-400 mx-auto">
            <FileDown className="w-6 h-6" />
          </div>
          <h1 className="text-2xl font-bold text-slate-100">
            Export CodeLens Analysis Report
          </h1>
          <p className="text-xs text-slate-400">
            Download the comprehensive software engineering audit report in official publication-ready PDF or raw structured JSON formats.
          </p>
        </div>

        {/* Download Buttons Card */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-lg mx-auto pt-2">
          <a
            href={api.getPdfReportUrl(data.id)}
            download
            className="p-5 bg-slate-950 border border-slate-800 hover:border-blue-500/50 rounded-xl flex flex-col items-center justify-center space-y-2 transition-all group text-center"
          >
            <FileText className="w-8 h-8 text-blue-400 group-hover:scale-105 transition-transform" />
            <div className="font-semibold text-sm text-slate-200">Download PDF Report</div>
            <p className="text-[11px] text-slate-500">
              Formatted multi-page summary with health score, tables, and SHAP insights.
            </p>
          </a>

          <a
            href={api.getJsonReportUrl(data.id)}
            download
            className="p-5 bg-slate-950 border border-slate-800 hover:border-blue-500/50 rounded-xl flex flex-col items-center justify-center space-y-2 transition-all group text-center"
          >
            <FileDown className="w-8 h-8 text-emerald-400 group-hover:scale-105 transition-transform" />
            <div className="font-semibold text-sm text-slate-200">Download JSON Data</div>
            <p className="text-[11px] text-slate-500">
              Complete raw JSON dump of all AST metrics, findings, and graph topologies.
            </p>
          </a>
        </div>

        {/* Report Overview Snapshot */}
        <div className="p-5 bg-slate-950/60 border border-slate-800/80 rounded-xl space-y-3 text-xs">
          <h3 className="font-semibold text-slate-300">Report Summary Overview</h3>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-slate-400 pt-1">
            <div>
              <span className="text-[10px] uppercase font-semibold text-slate-500">Repository</span>
              <div className="text-slate-200 font-medium">{data.repository_name}</div>
            </div>
            <div>
              <span className="text-[10px] uppercase font-semibold text-slate-500">Health Score</span>
              <div className="text-emerald-400 font-bold">{data.health_score}/100</div>
            </div>
            <div>
              <span className="text-[10px] uppercase font-semibold text-slate-500">Analyzed Files</span>
              <div className="text-slate-200 font-medium">{data.total_files} ({data.total_loc.toLocaleString()} LOC)</div>
            </div>
            <div>
              <span className="text-[10px] uppercase font-semibold text-slate-500">Critical Issues</span>
              <div className="text-red-400 font-bold">{data.critical_issues} issues</div>
            </div>
          </div>
        </div>

        {/* Governance Disclaimer */}
        <div className="p-4 bg-slate-950 border border-slate-800 rounded-xl flex items-start gap-3 text-xs text-slate-400">
          <Info className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <div className="font-semibold text-slate-300">Academic & Engineering Disclaimer</div>
            <p className="text-[11px] leading-relaxed">
              CodeLens provides static analysis, predictive risk assessment and heuristic engineering guidance.
              Results should be reviewed by qualified developers and are not guarantees of future software failure.
              Static workload scenarios represent mathematical simulations and should not be confused with physical load tests.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ReportDownload;
