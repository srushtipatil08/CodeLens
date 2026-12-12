import React, { useEffect, useState } from 'react';
import {
  Cpu,
  CheckCircle2,
  AlertCircle,
  RefreshCw,
  Play,
  Layers,
  Database,
  Info
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip
} from 'recharts';
import api from '../services/api';
import { MLStatus } from '../types';

export const ModelManagement: React.FC = () => {
  const [status, setStatus] = useState<MLStatus | null>(null);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [selectedAlgo, setSelectedAlgo] = useState('random_forest');
  const [message, setMessage] = useState<string | null>(null);

  const fetchStatus = async () => {
    try {
      setLoading(true);
      const res = await api.getMLStatus();
      setStatus(res);
    } catch (err) {
      console.error('Failed to fetch ML status:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, []);

  const handleTrain = async () => {
    try {
      setTraining(true);
      setMessage(null);
      const res = await api.trainML(selectedAlgo);
      setMessage(res.message);
      await fetchStatus();
    } catch (err: any) {
      setMessage(`Training failed: ${err?.response?.data?.detail || err.message}`);
    } finally {
      setTraining(false);
    }
  };

  if (loading) {
    return (
      <div className="h-96 flex flex-col items-center justify-center space-y-3 text-slate-400">
        <div className="w-8 h-8 border-2 border-blue-500 border-t-transparent rounded-full animate-spin" />
        <span className="text-sm">Retrieving ML model metadata and evaluation status...</span>
      </div>
    );
  }

  const fiData = status?.feature_importances
    ? Object.entries(status.feature_importances)
        .map(([feature, importance]) => ({
          feature: feature.replace(/_/g, ' '),
          importance: Math.round(importance * 1000) / 10
        }))
        .sort((a, b) => b.importance - a.importance)
        .slice(0, 8)
    : [];

  return (
    <div className="max-w-5xl mx-auto space-y-6 pb-12">
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold text-blue-400 mb-1">
          <Cpu className="w-4 h-4" />
          <span>Machine Learning Lifecycle & Reproducibility</span>
        </div>
        <h1 className="text-2xl font-bold text-slate-100 tracking-tight">
          Defect Risk Model & Training Pipeline
        </h1>
        <p className="text-xs text-slate-400 mt-1">
          Inspect model validation metrics, feature importance rankings, and train supervised classifiers.
        </p>
      </div>

      {message && (
        <div className="p-4 bg-blue-950/60 border border-blue-800 rounded-xl text-xs text-blue-200 flex items-center gap-2.5">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      {/* Model Status Card */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800 pb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-blue-600/20 border border-blue-500/30 flex items-center justify-center text-blue-400">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-200">{status?.model_name}</h2>
              <p className="text-xs text-slate-400">{status?.status_message}</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {status?.dataset_type && (
              <span className="text-[11px] px-2.5 py-0.5 rounded-full font-medium bg-slate-800 text-slate-300 border border-slate-700">
                Corpus: {status.dataset_type.replace(/_/g, ' ').toUpperCase()}
              </span>
            )}
            <span
              className={`text-xs px-3 py-1 rounded-full font-semibold border ${
                status?.model_trained
                  ? 'bg-emerald-950/60 text-emerald-400 border-emerald-800'
                  : 'bg-amber-950/60 text-amber-400 border-amber-800'
              }`}
            >
              {status?.model_trained ? 'Active Custom ML Model' : 'Baseline Heuristic Active'}
            </span>
          </div>
        </div>

        {/* Evaluation Metrics Grid */}
        {status?.metrics && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Held-Out Test Set Evaluation (Heuristic Reference Corpus)
              </h3>
              <span className="text-[11px] text-slate-500 font-mono">
                Stratified 80/20 Split &bull; No Data Leakage
              </span>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl">
                <span className="text-[11px] text-slate-400 uppercase font-semibold">Accuracy</span>
                <div className="text-2xl font-bold text-slate-100 mt-1">
                  {(status.metrics.accuracy * 100).toFixed(1)}%
                </div>
              </div>
              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl">
                <span className="text-[11px] text-slate-400 uppercase font-semibold">Precision</span>
                <div className="text-2xl font-bold text-slate-100 mt-1">
                  {(status.metrics.precision * 100).toFixed(1)}%
                </div>
              </div>
              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl">
                <span className="text-[11px] text-slate-400 uppercase font-semibold">Recall</span>
                <div className="text-2xl font-bold text-slate-100 mt-1">
                  {(status.metrics.recall * 100).toFixed(1)}%
                </div>
              </div>
              <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl">
                <span className="text-[11px] text-slate-400 uppercase font-semibold">F1-Score</span>
                <div className="text-2xl font-bold text-emerald-400 mt-1">
                  {(status.metrics.f1_score * 100).toFixed(1)}%
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Feature Importances Chart */}
        {fiData.length > 0 && (
          <div className="space-y-3 pt-2">
            <h3 className="text-xs font-semibold text-slate-300 uppercase tracking-wider">
              Top Feature Importances (Gini Impurity Metric)
            </h3>
            <div className="h-56 bg-slate-950/40 p-4 border border-slate-800 rounded-xl">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={fiData} layout="vertical" margin={{ left: 100, right: 20, top: 10, bottom: 10 }}>
                  <XAxis type="number" stroke="#64748b" fontSize={11} unit="%" />
                  <YAxis type="category" dataKey="feature" stroke="#64748b" fontSize={11} width={110} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px' }}
                    formatter={(val: any) => [`${val}%`, 'Relative Importance']}
                  />
                  <Bar dataKey="importance" fill="#3b82f6" radius={[0, 4, 4, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        )}

        {/* Train Model Form */}
        <div className="p-5 bg-slate-950 border border-slate-800 rounded-xl space-y-4">
          <div>
            <h3 className="text-sm font-semibold text-slate-200">Retrain Model Pipeline</h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Trains a fresh classifier on the pre-processed software defect dataset using stratified 80/20 train/test separation.
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-center gap-3">
            <select
              value={selectedAlgo}
              onChange={(e) => setSelectedAlgo(e.target.value)}
              className="w-full sm:w-64 bg-slate-900 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-blue-500"
            >
              <option value="random_forest">Random Forest Classifier (Default)</option>
              <option value="logistic_regression">Logistic Regression (Linear)</option>
              <option value="xgboost">XGBoost Classifier (Gradient Boosted)</option>
            </select>

            <button
              onClick={handleTrain}
              disabled={training}
              className="w-full sm:w-auto bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-xs font-semibold px-4 py-2 rounded-lg transition-colors flex items-center justify-center gap-2"
            >
              {training ? (
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              ) : (
                <Play className="w-3.5 h-3.5 fill-current" />
              )}
              <span>{training ? 'Training Model...' : 'Train Model'}</span>
            </button>
          </div>
        </div>

        {/* Governance Disclaimer */}
        <div className="p-3.5 bg-slate-950/60 border border-slate-800 rounded-xl flex items-start gap-3 text-xs text-slate-400">
          <Info className="w-4 h-4 text-blue-400 shrink-0 mt-0.5" />
          <div className="space-y-1">
            <p className="text-slate-300 font-semibold">
              Empirical ML Integrity & Academic Evaluation Disclosure:
            </p>
            <p>
              {status?.disclaimer || (
                "Evaluation metrics reflect model convergence on a held-out test split of the heuristic software engineering reference corpus. CodeLens does not manufacture or fabricate ML accuracy and never claims 100% defect prediction certainty on arbitrary external codebases."
              )}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ModelManagement;
