import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { History as HistoryIcon, ArrowRight, Calendar, FileCode, CheckCircle2 } from 'lucide-react';
import api from '../services/api';
import { AnalysisSummary } from '../types';
import SeverityBadge from '../components/common/SeverityBadge';

export const History: React.FC = () => {
  const [history, setHistory] = useState<AnalysisSummary[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        setLoading(true);
        const res = await api.getHistory();
        setHistory(res);
      } catch (err) {
        console.error('Failed to load history:', err);
      } finally {
        setLoading(false);
      }
    };
    fetchHistory();
  }, []);

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Loading analysis history...</span>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      <div>
        <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
          Analysis History & Audit Log
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Review previous repository analyses, health score trends, and inspect historical reports.
        </p>
      </div>

      {history.length > 0 ? (
        <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950/80 border-b border-slate-800 text-slate-400 uppercase tracking-wider font-semibold">
              <tr>
                <th className="p-4">Repository</th>
                <th className="p-4">Timestamp</th>
                <th className="p-4">Health</th>
                <th className="p-4">Files / LOC</th>
                <th className="p-4">Risk Tier</th>
                <th className="p-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {history.map((item) => (
                <tr key={item.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="p-4 font-semibold text-slate-200">
                    {item.repository_name}
                  </td>
                  <td className="p-4 text-slate-400 font-mono text-[11px]">
                    {new Date(item.created_at).toLocaleString()}
                  </td>
                  <td className="p-4">
                    <span
                      className={`font-bold ${
                        item.health_score >= 80
                          ? 'text-emerald-400'
                          : item.health_score >= 50
                          ? 'text-amber-400'
                          : 'text-red-400'
                      }`}
                    >
                      {item.health_score}/100
                    </span>
                  </td>
                  <td className="p-4 text-slate-400">
                    {item.total_files} files • {item.total_loc.toLocaleString()} LOC
                  </td>
                  <td className="p-4">
                    <SeverityBadge severity={item.overall_predicted_risk} size="sm" />
                  </td>
                  <td className="p-4 text-right">
                    <Link
                      to={`/dashboard/${item.id}`}
                      className="inline-flex items-center gap-1.5 text-blue-400 hover:text-blue-300 font-medium"
                    >
                      <span>View</span>
                      <ArrowRight className="w-3.5 h-3.5" />
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="p-12 text-center bg-slate-900 border border-slate-800 rounded-2xl text-slate-500 space-y-3">
          <HistoryIcon className="w-10 h-10 text-slate-600 mx-auto" />
          <p className="text-sm">No historical analyses found. Run a new analysis or try the demo repository.</p>
          <Link to="/upload" className="inline-block bg-blue-600 text-white text-xs font-semibold px-4 py-2 rounded-lg">
            Start New Analysis
          </Link>
        </div>
      )}
    </div>
  );
};

export default History;
