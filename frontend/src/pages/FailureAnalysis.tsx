import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  LineChart,
  Line
} from 'recharts';
import {
  GitFork,
  AlertTriangle,
  Zap,
  Layers,
  Database,
  Info,
  Clock,
  Cpu
} from 'lucide-react';
import api from '../services/api';
import { FailurePath, ScalabilitySimulation, WorkloadScenarioResult } from '../types';

export const FailureAnalysis: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [paths, setPaths] = useState<FailurePath[]>([]);
  const [selectedPathIndex, setSelectedPathIndex] = useState(0);
  const [scalability, setScalability] = useState<ScalabilitySimulation | null>(null);
  const [selectedScenarioIndex, setSelectedScenarioIndex] = useState(1); // Default to 1,000 requests
  const [loading, setLoading] = useState(true);

  const [nodes, setNodes, onNodesChange] = useNodesState<any>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<any>([]);

  useEffect(() => {
    const loadData = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const [pRes, sRes] = await Promise.all([
          api.getFailurePaths(id),
          api.simulateScalability(id)
        ]);
        setPaths(pRes);
        setScalability(sRes);

        if (pRes.length > 0) {
          setNodes(pRes[0].nodes || []);
          setEdges(pRes[0].edges || []);
        }
      } catch (err) {
        console.error('Failed to load failure paths:', err);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [id]);

  const handleSelectPath = (index: number) => {
    setSelectedPathIndex(index);
    if (paths[index]) {
      setNodes(paths[index].nodes || []);
      setEdges(paths[index].edges || []);
    }
  };

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Synthesizing failure propagation chains and scalability models...</span>
      </div>
    );
  }

  const currentScenario: WorkloadScenarioResult | undefined =
    scalability?.scenarios?.[selectedScenarioIndex];

  // Chart data formatting
  const chartData = scalability?.scenarios?.map((s) => ({
    load: `${s.request_count.toLocaleString()} reqs`,
    db_ops: s.estimated_db_operations,
    risk: Math.round(s.latency_risk_score * 100)
  })) || [];

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs font-semibold text-amber-400 mb-1">
            <GitFork className="w-4 h-4" />
            <span>Potential Failure Propagation & Heuristic Scalability Simulation</span>
          </div>
          <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
            Failure Path & Workload Scalability Advisor
          </h1>
        </div>
      </div>

      {/* Scenario Selector Pill Bar */}
      {paths.length > 1 && (
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          {paths.map((p, idx) => (
            <button
              key={p.id}
              onClick={() => handleSelectPath(idx)}
              className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors shrink-0 ${
                selectedPathIndex === idx
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              {p.title}
            </button>
          ))}
        </div>
      )}

      {/* Interactive React Flow Diagram */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-lg">
        <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/80">
          <div>
            <h3 className="text-sm font-semibold text-slate-200">
              {paths[selectedPathIndex]?.title || 'Failure Propagation Chain'}
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              {paths[selectedPathIndex]?.description}
            </p>
          </div>
          <span className="text-xs font-semibold px-2.5 py-1 rounded bg-red-950 text-red-400 border border-red-800">
            {paths[selectedPathIndex]?.bottleneck_type || 'Bottleneck'}
          </span>
        </div>

        <div className="h-[380px] w-full bg-slate-950">
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            fitView
          >
            <Background color="#1e293b" gap={16} />
            <Controls className="bg-slate-900 border border-slate-800 text-white fill-current" />
            <MiniMap
              nodeColor={() => '#3b82f6'}
              maskColor="rgba(15, 23, 42, 0.7)"
              className="bg-slate-900 border border-slate-800 rounded"
            />
          </ReactFlow>
        </div>
      </div>

      {/* Workload Simulation Section */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-800 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-200 flex items-center gap-2">
              <Zap className="w-4 h-4 text-blue-400" />
              Workload Scalability Assessment
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Heuristic operation projection modeling discrete SQL/IO operations across request volumes.
            </p>
          </div>

          {/* Workload Buttons */}
          <div className="flex items-center gap-1.5 bg-slate-950 p-1 rounded-xl border border-slate-800">
            {scalability?.scenarios?.map((sc, idx) => (
              <button
                key={sc.request_count}
                onClick={() => setSelectedScenarioIndex(idx)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${
                  selectedScenarioIndex === idx
                    ? 'bg-blue-600 text-white shadow-sm shadow-blue-600/40'
                    : 'text-slate-400 hover:text-slate-200'
                }`}
              >
                {sc.request_count.toLocaleString()} reqs
              </button>
            ))}
          </div>
        </div>

        {/* Selected Scenario Cards */}
        {currentScenario && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                Projected DB Operations
              </span>
              <div className="text-2xl font-bold text-blue-400">
                {currentScenario.estimated_db_operations.toLocaleString()}{' '}
                <span className="text-xs font-normal text-slate-500">queries</span>
              </div>
              <p className="text-[11px] text-slate-400">
                Scaled from O(N) iterative execution across {currentScenario.request_count.toLocaleString()} requests.
              </p>
            </div>

            <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                Latency Risk Score
              </span>
              <div className="text-2xl font-bold text-amber-400">
                {Math.round(currentScenario.latency_risk_score * 100)}%{' '}
                <span className="text-xs font-semibold px-2 py-0.5 rounded bg-amber-950/60 border border-amber-800 text-amber-300">
                  {currentScenario.risk_tier}
                </span>
              </div>
              <p className="text-[11px] text-slate-400">{currentScenario.projected_degradation}</p>
            </div>

            <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-semibold text-slate-400 uppercase tracking-wider">
                Primary Bottleneck
              </span>
              <div className="text-sm font-semibold text-red-300 mt-1">
                {scalability?.primary_bottleneck || 'None'}
              </div>
              <p className="text-[11px] text-slate-400 mt-1 leading-relaxed">
                {scalability?.recommendation_summary}
              </p>
            </div>
          </div>
        )}

        {/* Scalability Growth Charts */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 pt-2">
          <div className="bg-slate-950/60 border border-slate-800/80 rounded-xl p-4 space-y-3">
            <h4 className="text-xs font-semibold text-slate-300">
              Database Query Expansion Curve
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={chartData} margin={{ top: 10, right: 10, left: 10, bottom: 20 }}>
                  <XAxis dataKey="load" stroke="#64748b" fontSize={11} />
                  <YAxis stroke="#64748b" fontSize={11} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                    formatter={(val: any) => [val.toLocaleString(), 'Est. DB Queries']}
                  />
                  <Bar dataKey="db_ops" fill="#3b82f6" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="bg-slate-950/60 border border-slate-800/80 rounded-xl p-4 space-y-3">
            <h4 className="text-xs font-semibold text-slate-300">
              Projected Latency Risk (%)
            </h4>
            <div className="h-56">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData} margin={{ top: 10, right: 10, left: 10, bottom: 20 }}>
                  <XAxis dataKey="load" stroke="#64748b" fontSize={11} />
                  <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                    formatter={(val: any) => [`${val}%`, 'Latency Risk Score']}
                  />
                  <Line type="monotone" dataKey="risk" stroke="#ef4444" strokeWidth={2} dot={{ r: 4 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>

        {/* Academic Transparency Alert */}
        <div className="p-3 bg-slate-950 border border-slate-800 rounded-xl flex items-start gap-2.5 text-xs text-slate-400">
          <Info className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
          <span>
            <b>Academic Governance Note:</b> Workload scaling numbers represent heuristic scalability simulation
            derived from static loop structures and query counts. They model potential failure propagation bounds,
            not physical load tests executed in production environments.
          </span>
        </div>
      </div>
    </div>
  );
};

export default FailureAnalysis;
