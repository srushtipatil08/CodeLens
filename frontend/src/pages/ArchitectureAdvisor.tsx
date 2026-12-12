import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  ReactFlow,
  Background,
  Controls,
  useNodesState,
  useEdgesState
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import {
  Network,
  Lightbulb,
  CheckCircle2,
  AlertCircle,
  HelpCircle,
  ArrowRight,
  BookOpen
} from 'lucide-react';
import api from '../services/api';
import { ArchitectureRecommendation } from '../types';

export const ArchitectureAdvisor: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [recs, setRecs] = useState<ArchitectureRecommendation[]>([]);
  const [selectedRecIndex, setSelectedRecIndex] = useState(0);
  const [activeTab, setActiveTab] = useState<'CURRENT' | 'PROPOSED'>('PROPOSED');
  const [loading, setLoading] = useState(true);

  const [nodes, setNodes, onNodesChange] = useNodesState<any>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<any>([]);

  useEffect(() => {
    const loadData = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const res = await api.getArchitecture(id);
        setRecs(res);
        if (res.length > 0) {
          updateGraph(res[0], 'PROPOSED');
        }
      } catch (err) {
        console.error('Failed to load architecture recommendations:', err);
      } finally {
        setLoading(false);
      }
    };
    loadData();
  }, [id]);

  const updateGraph = (rec: ArchitectureRecommendation, tab: 'CURRENT' | 'PROPOSED') => {
    if (tab === 'CURRENT') {
      setNodes(rec.current_graph?.nodes || []);
      setEdges(rec.current_graph?.edges || []);
    } else {
      setNodes(rec.proposed_graph?.nodes || []);
      setEdges(rec.proposed_graph?.edges || []);
    }
  };

  const handleTabChange = (tab: 'CURRENT' | 'PROPOSED') => {
    setActiveTab(tab);
    if (recs[selectedRecIndex]) {
      updateGraph(recs[selectedRecIndex], tab);
    }
  };

  const handleSelectRec = (index: number) => {
    setSelectedRecIndex(index);
    if (recs[index]) {
      updateGraph(recs[index], activeTab);
    }
  };

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Synthesizing modern architectural patterns...</span>
      </div>
    );
  }

  const currentRec = recs[selectedRecIndex];

  return (
    <div className="space-y-6 max-w-7xl mx-auto pb-12">
      {/* Header */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold text-blue-400 mb-1">
          <Network className="w-4 h-4" />
          <span>Architectural Modernization & Scalability Patterns</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
          Scalable Architecture Advisor
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Analyzes structural coupling and iterative bottlenecks to recommend decoupled, event-driven architectures.
        </p>
      </div>

      {/* Recommendations Selection Bar */}
      {recs.length > 1 && (
        <div className="flex items-center gap-2 overflow-x-auto pb-1">
          {recs.map((r, idx) => (
            <button
              key={r.id}
              onClick={() => handleSelectRec(idx)}
              className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-colors shrink-0 ${
                selectedRecIndex === idx
                  ? 'bg-blue-600 text-white'
                  : 'bg-slate-900 border border-slate-800 text-slate-400 hover:text-slate-200'
              }`}
            >
              {r.title}
            </button>
          ))}
        </div>
      )}

      {currentRec ? (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Main Visualizer (8 Cols) */}
          <div className="lg:col-span-8 bg-slate-900 border border-slate-800 rounded-2xl overflow-hidden shadow-xl flex flex-col">
            <div className="p-4 border-b border-slate-800 flex items-center justify-between bg-slate-900/90">
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold text-slate-200">Architecture View:</span>
                <div className="flex items-center bg-slate-950 p-1 rounded-lg border border-slate-800">
                  <button
                    onClick={() => handleTabChange('CURRENT')}
                    className={`px-3 py-1 rounded text-xs font-medium transition-colors ${
                      activeTab === 'CURRENT'
                        ? 'bg-red-950 text-red-300 border border-red-800/80 font-semibold'
                        : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    Current Architecture
                  </button>
                  <button
                    onClick={() => handleTabChange('PROPOSED')}
                    className={`px-3 py-1 rounded text-xs font-medium transition-colors ${
                      activeTab === 'PROPOSED'
                        ? 'bg-emerald-950 text-emerald-300 border border-emerald-800/80 font-semibold'
                        : 'text-slate-400 hover:text-slate-200'
                    }`}
                  >
                    Proposed Modern Architecture
                  </button>
                </div>
              </div>

              <span
                className={`text-xs font-mono px-2 py-0.5 rounded border ${
                  activeTab === 'CURRENT'
                    ? 'bg-red-950/40 border-red-900 text-red-400'
                    : 'bg-emerald-950/40 border-emerald-900 text-emerald-400'
                }`}
              >
                {activeTab === 'CURRENT' ? 'Monolithic / Bottlenecked' : 'Decoupled / Scalable'}
              </span>
            </div>

            <div className="h-[480px] w-full bg-slate-950">
              <ReactFlow
                nodes={nodes}
                edges={edges}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                fitView
              >
                <Background color="#1e293b" gap={16} />
                <Controls className="bg-slate-900 border border-slate-800 text-white" />
              </ReactFlow>
            </div>
          </div>

          {/* Rationale & Recommendations Drawer (4 Cols) */}
          <div className="lg:col-span-4 space-y-4">
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 space-y-4">
              <h3 className="font-bold text-slate-200 text-sm flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-blue-400" />
                Engineering Blueprint
              </h3>

              <div className="space-y-3 text-xs">
                <div>
                  <span className="font-semibold text-slate-400 uppercase tracking-wider text-[10px]">
                    Detected Anti-Pattern
                  </span>
                  <div className="text-red-400 font-medium mt-0.5">
                    {currentRec.pattern_detected}
                  </div>
                </div>

                <div>
                  <span className="font-semibold text-slate-400 uppercase tracking-wider text-[10px]">
                    Why It Matters (Engineering Impact)
                  </span>
                  <p className="text-slate-300 mt-1 leading-relaxed">
                    {currentRec.why_it_matters}
                  </p>
                </div>

                <div>
                  <span className="font-semibold text-slate-400 uppercase tracking-wider text-[10px]">
                    Recommended Principle
                  </span>
                  <div className="text-emerald-400 font-semibold mt-0.5">
                    {currentRec.engineering_principle}
                  </div>
                </div>

                <div className="p-3 bg-blue-950/30 border border-blue-900/40 rounded-xl space-y-1.5">
                  <div className="flex items-center gap-2 font-semibold text-blue-300">
                    <Lightbulb className="w-4 h-4 text-amber-400" />
                    <span>Implementation Roadmap</span>
                  </div>
                  <div className="text-slate-300 text-[11px] whitespace-pre-line leading-relaxed">
                    {currentRec.recommendation_text}
                  </div>
                </div>
              </div>
            </div>

            <div className="p-4 bg-slate-900/50 border border-slate-800 rounded-xl text-slate-400 text-xs flex items-start gap-2">
              <HelpCircle className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
              <span>
                <b>Advisory Principle:</b> CodeLens provides architectural guidance rather than automatic code replacement.
                Architecture trade-offs must be balanced against business velocity and hosting costs.
              </span>
            </div>
          </div>
        </div>
      ) : (
        <div className="p-12 text-center bg-slate-900 border border-slate-800 rounded-2xl text-slate-500">
          No architectural anti-patterns detected. Current structure adheres to clean modular principles.
        </div>
      )}
    </div>
  );
};

export default ArchitectureAdvisor;
