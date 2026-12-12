import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  AlertTriangle,
  Search,
  Filter,
  ExternalLink,
  Code2,
  ChevronDown,
  ChevronUp,
  Lightbulb,
  ShieldCheck
} from 'lucide-react';
import api from '../services/api';
import { Finding } from '../types';
import SeverityBadge from '../components/common/SeverityBadge';

export const Findings: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [findings, setFindings] = useState<Finding[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [severityFilter, setSeverityFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [expandedId, setExpandedId] = useState<string | null>(null);

  useEffect(() => {
    const loadFindings = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const res = await api.getFindings(id);
        setFindings(res);
      } catch (err) {
        console.error('Failed to load findings:', err);
      } finally {
        setLoading(false);
      }
    };
    loadFindings();
  }, [id]);

  const toggleExpand = (findingId: string) => {
    setExpandedId(expandedId === findingId ? null : findingId);
  };

  const filtered = findings.filter((f) => {
    const matchesSev = severityFilter === 'ALL' || f.severity === severityFilter;
    const matchesCat = categoryFilter === 'ALL' || f.category.toLowerCase() === categoryFilter.toLowerCase();
    const matchesSearch =
      !searchQuery ||
      f.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      f.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      f.file_path.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesSev && matchesCat && matchesSearch;
  });

  const categories = Array.from(new Set(findings.map((f) => f.category)));

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Filtering and prioritizing repository findings...</span>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
            Code Issues & Anti-Patterns
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Prioritized static analysis findings, architectural code smells, and security alerts.
          </p>
        </div>
        <div className="text-xs text-slate-400 font-mono bg-slate-900 border border-slate-800 px-3 py-1.5 rounded-lg">
          Showing <b>{filtered.length}</b> of <b>{findings.length}</b> findings
        </div>
      </div>

      {/* Filter Bar */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-4 flex flex-col md:flex-row items-center gap-3">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 absolute left-3 top-3 text-slate-500" />
          <input
            type="text"
            placeholder="Search findings by title, file, or keyword..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-xl pl-9 pr-4 py-2 text-xs text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="flex items-center gap-2 w-full md:w-auto">
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
          >
            <option value="ALL">All Severities</option>
            <option value="CRITICAL">Critical</option>
            <option value="HIGH">High</option>
            <option value="MEDIUM">Medium</option>
            <option value="LOW">Low</option>
          </select>

          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500 capitalize"
          >
            <option value="ALL">All Categories</option>
            {categories.map((c) => (
              <option key={c} value={c}>
                {c.replace('_', ' ')}
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Findings List */}
      <div className="space-y-3">
        {filtered.length > 0 ? (
          filtered.map((finding) => {
            const isExpanded = expandedId === finding.id;
            return (
              <div
                key={finding.id}
                className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden transition-all hover:border-slate-700"
              >
                <div
                  onClick={() => toggleExpand(finding.id)}
                  className="p-4 flex items-start justify-between gap-4 cursor-pointer"
                >
                  <div className="flex items-start gap-3">
                    <SeverityBadge severity={finding.severity} size="sm" />
                    <div className="space-y-1">
                      <h3 className="text-sm font-semibold text-slate-200 hover:text-blue-400 transition-colors">
                        {finding.title}
                      </h3>
                      <div className="flex items-center gap-2 text-xs text-slate-400">
                        <span className="font-mono text-slate-300">
                          {finding.file_path}:L{finding.line}
                        </span>
                        <span>•</span>
                        <span className="capitalize bg-slate-800 px-2 py-0.5 rounded text-[11px] text-slate-400 border border-slate-700">
                          {finding.category.replace('_', ' ')}
                        </span>
                        <span>•</span>
                        <span className="text-[11px] text-slate-500">Source: {finding.tool_source}</span>
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <Link
                      to={`/code/${id}`}
                      onClick={(e) => e.stopPropagation()}
                      className="text-xs text-slate-400 hover:text-blue-400 flex items-center gap-1 p-1.5 rounded-lg hover:bg-slate-800"
                      title="Inspect in Code Editor"
                    >
                      <Code2 className="w-4 h-4" />
                    </Link>
                    <button className="text-slate-500 hover:text-slate-300 p-1">
                      {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                {isExpanded && (
                  <div className="px-5 pb-5 pt-1 border-t border-slate-800 space-y-3 bg-slate-950/40 text-xs">
                    <div>
                      <h4 className="font-semibold text-slate-300 mb-1">Issue Description</h4>
                      <p className="text-slate-400 leading-relaxed">{finding.description}</p>
                    </div>

                    <div>
                      <h4 className="font-semibold text-slate-300 mb-1">Technical Rationale & Impact</h4>
                      <p className="text-slate-400 leading-relaxed">{finding.technical_explanation}</p>
                    </div>

                    {finding.evidence && (
                      <div>
                        <h4 className="font-semibold text-slate-300 mb-1">Code Evidence</h4>
                        <pre className="p-3 bg-slate-950 border border-slate-800 rounded-lg font-mono text-[11px] text-amber-300 overflow-x-auto">
                          {finding.evidence}
                        </pre>
                      </div>
                    )}

                    <div className="p-3 bg-blue-950/30 border border-blue-900/40 rounded-xl space-y-1">
                      <div className="flex items-center gap-2 font-semibold text-blue-300">
                        <Lightbulb className="w-4 h-4 text-amber-400" />
                        <span>Actionable Recommendation</span>
                      </div>
                      <p className="text-slate-300 leading-relaxed">{finding.recommendation}</p>
                    </div>
                  </div>
                )}
              </div>
            );
          })
        ) : (
          <div className="p-12 text-center bg-slate-900 border border-slate-800 rounded-2xl space-y-3 text-slate-500">
            <ShieldCheck className="w-10 h-10 text-emerald-400 mx-auto" />
            <p className="text-sm">No findings match the selected filters.</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Findings;
