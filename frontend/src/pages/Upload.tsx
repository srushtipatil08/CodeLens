import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  UploadCloud,
  FolderOpen,
  Play,
  CheckCircle2,
  AlertCircle,
  Loader2,
  FileCode,
  ShieldCheck,
  Zap
} from 'lucide-react';
import api from '../services/api';

const ANALYSIS_STAGES = [
  'Repository validation & safe unpack',
  'Python source file discovery & filtering',
  'AST syntax parsing & AST visitor metrics',
  'Cyclomatic complexity & Halstead analysis',
  'Module dependency graph & coupling (Ca/Ce)',
  'Code smell & architectural anti-pattern detection',
  'Security static analysis (AST + Bandit/Ruff)',
  '18-Dimensional ML feature extraction',
  'Machine learning defect risk prediction',
  'SHAP explainability & feature attribution',
  'Failure path propagation graph generation',
  'Workload scalability simulation (100-100k reqs)',
  'Database record persistence & report preparation'
];

export const Upload: React.FC = () => {
  const navigate = useNavigate();
  const [dragActive, setDragActive] = useState(false);
  const [localPath, setLocalPath] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [activeStage, setActiveStage] = useState(0);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  // Simulate smooth stage progress indicator while server processes
  useEffect(() => {
    let interval: any;
    if (isAnalyzing && activeStage < ANALYSIS_STAGES.length - 1) {
      interval = setInterval(() => {
        setActiveStage((prev) => (prev < ANALYSIS_STAGES.length - 2 ? prev + 1 : prev));
      }, 400);
    }
    return () => clearInterval(interval);
  }, [isAnalyzing, activeStage]);

  const handleZipUpload = async (file: File) => {
    if (!file.name.endsWith('.zip')) {
      setErrorMessage('Please upload a valid .zip compressed Python repository.');
      return;
    }

    try {
      setErrorMessage(null);
      setIsAnalyzing(true);
      setActiveStage(0);

      const res = await api.uploadZip(file);
      setActiveStage(ANALYSIS_STAGES.length - 1);
      setTimeout(() => {
        navigate(`/dashboard/${res.id}`);
      }, 500);
    } catch (err: any) {
      setIsAnalyzing(false);
      setErrorMessage(err?.response?.data?.detail || 'Analysis failed. Please check archive contents.');
    }
  };

  const handleLocalAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!localPath.trim()) return;

    try {
      setErrorMessage(null);
      setIsAnalyzing(true);
      setActiveStage(0);

      const res = await api.analyzeLocal(localPath.trim());
      setActiveStage(ANALYSIS_STAGES.length - 1);
      setTimeout(() => {
        navigate(`/dashboard/${res.id}`);
      }, 500);
    } catch (err: any) {
      setIsAnalyzing(false);
      setErrorMessage(err?.response?.data?.detail || 'Failed to analyze directory.');
    }
  };

  const handleDemoAnalyze = async () => {
    try {
      setErrorMessage(null);
      setIsAnalyzing(true);
      setActiveStage(0);

      const res = await api.analyzeDemo();
      setActiveStage(ANALYSIS_STAGES.length - 1);
      setTimeout(() => {
        navigate(`/dashboard/${res.id}`);
      }, 500);
    } catch (err: any) {
      setIsAnalyzing(false);
      setErrorMessage(err?.response?.data?.detail || 'Failed to analyze demo repository.');
    }
  };

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleZipUpload(e.dataTransfer.files[0]);
    }
  };

  return (
    <div className="max-w-4xl mx-auto py-8 space-y-8">
      <div className="text-center space-y-3">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-xs font-semibold">
          <Zap className="w-3.5 h-3.5" />
          Final-Year Capstone Project – AI & Data Science
        </div>
        <h1 className="text-3xl font-extrabold text-slate-100 tracking-tight sm:text-4xl">
          CodeLens Software Quality & Failure Advisor
        </h1>
        <p className="text-sm text-slate-400 max-w-2xl mx-auto leading-relaxed">
          Upload a Python repository for automated AST structural metrics, machine learning defect-risk prediction,
          SHAP explainability, potential failure path simulation, and scalable architecture recommendations.
        </p>
      </div>

      {errorMessage && (
        <div className="p-4 bg-red-950/60 border border-red-800 rounded-xl flex items-center gap-3 text-red-300 text-sm">
          <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {isAnalyzing ? (
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-8 space-y-6 shadow-xl">
          <div className="flex items-center justify-between border-b border-slate-800 pb-4">
            <div className="flex items-center gap-3">
              <Loader2 className="w-6 h-6 text-blue-400 animate-spin" />
              <div>
                <h3 className="font-semibold text-slate-200">Executing Multi-Stage Analysis</h3>
                <p className="text-xs text-slate-400">
                  Stage {activeStage + 1} of {ANALYSIS_STAGES.length}: {ANALYSIS_STAGES[activeStage]}
                </p>
              </div>
            </div>
            <span className="text-xs font-mono font-bold text-blue-400 bg-blue-500/10 px-2.5 py-1 rounded-md border border-blue-500/20">
              {Math.round(((activeStage + 1) / ANALYSIS_STAGES.length) * 100)}%
            </span>
          </div>

          <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all duration-300"
              style={{ width: `${((activeStage + 1) / ANALYSIS_STAGES.length) * 100}%` }}
            />
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-2 text-xs pt-2">
            {ANALYSIS_STAGES.map((stage, idx) => {
              const isCompleted = idx < activeStage;
              const isCurrent = idx === activeStage;
              return (
                <div
                  key={stage}
                  className={`flex items-center gap-2 p-2 rounded-lg border transition-colors ${
                    isCompleted
                      ? 'bg-emerald-950/20 border-emerald-900/40 text-emerald-300'
                      : isCurrent
                      ? 'bg-blue-950/30 border-blue-800 text-blue-300 font-medium'
                      : 'bg-slate-900/40 border-slate-800/40 text-slate-500'
                  }`}
                >
                  {isCompleted ? (
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                  ) : isCurrent ? (
                    <Loader2 className="w-3.5 h-3.5 text-blue-400 animate-spin shrink-0" />
                  ) : (
                    <div className="w-3.5 h-3.5 rounded-full border border-slate-700 shrink-0" />
                  )}
                  <span className="truncate">{stage}</span>
                </div>
              );
            })}
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          {/* ZIP Dropzone */}
          <div
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-2xl p-10 text-center transition-all ${
              dragActive
                ? 'border-blue-500 bg-blue-950/20'
                : 'border-slate-700 hover:border-slate-600 bg-slate-900/60'
            }`}
          >
            <input
              type="file"
              id="zip-upload"
              accept=".zip"
              onChange={(e) => e.target.files?.[0] && handleZipUpload(e.target.files[0])}
              className="hidden"
            />
            <label htmlFor="zip-upload" className="cursor-pointer flex flex-col items-center space-y-3">
              <div className="w-14 h-14 rounded-2xl bg-blue-600/10 border border-blue-500/30 flex items-center justify-center text-blue-400">
                <UploadCloud className="w-7 h-7" />
              </div>
              <div>
                <span className="font-semibold text-slate-200 hover:text-blue-400">
                  Click to choose ZIP archive
                </span>{' '}
                or drag & drop
              </div>
              <p className="text-xs text-slate-500">
                Supports .zip packages containing Python code (Max 50MB). User code is never executed.
              </p>
            </label>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Analyze Local Path */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4">
              <div className="flex items-center gap-3 text-slate-200 font-semibold text-sm">
                <FolderOpen className="w-4 h-4 text-blue-400" />
                Analyze Local Directory
              </div>
              <form onSubmit={handleLocalAnalyze} className="space-y-3">
                <input
                  type="text"
                  placeholder="e.g. C:\projects\my_python_app"
                  value={localPath}
                  onChange={(e) => setLocalPath(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3.5 py-2 text-xs text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-500"
                />
                <button
                  type="submit"
                  disabled={!localPath.trim()}
                  className="w-full bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 font-medium text-xs py-2 rounded-lg transition-colors border border-slate-700"
                >
                  Analyze Local Directory
                </button>
              </form>
            </div>

            {/* Analyze Demo */}
            <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-4 flex flex-col justify-between">
              <div>
                <div className="flex items-center gap-3 text-slate-200 font-semibold text-sm">
                  <Play className="w-4 h-4 text-emerald-400 fill-current" />
                  Pre-Packaged Demo Repository
                </div>
                <p className="text-xs text-slate-400 mt-2 leading-relaxed">
                  Analyze our realistic E-Commerce microservice featuring database queries in loops,
                  hardcoded credentials, high cyclomatic complexity, and tight coupling.
                </p>
              </div>
              <button
                onClick={handleDemoAnalyze}
                className="w-full bg-blue-600 hover:bg-blue-500 text-white font-semibold text-xs py-2.5 rounded-lg transition-colors shadow-sm shadow-blue-600/30 flex items-center justify-center gap-2"
              >
                <Play className="w-3.5 h-3.5 fill-current" />
                <span>Launch Demo Analysis</span>
              </button>
            </div>
          </div>

          {/* Security & Academic Guarantees */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 pt-4">
            <div className="p-4 bg-slate-900/40 border border-slate-800/80 rounded-xl space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                <ShieldCheck className="w-4 h-4 text-emerald-400" />
                Zero Execution
              </div>
              <p className="text-[11px] text-slate-500">
                Uploaded code is parsed statically with Python AST and linters; no user code is ever executed.
              </p>
            </div>

            <div className="p-4 bg-slate-900/40 border border-slate-800/80 rounded-xl space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                <FileCode className="w-4 h-4 text-blue-400" />
                Line-Level Evidence
              </div>
              <p className="text-[11px] text-slate-500">
                Every code smell, security warning, and complexity issue includes exact source line locations.
              </p>
            </div>

            <div className="p-4 bg-slate-900/40 border border-slate-800/80 rounded-xl space-y-1.5">
              <div className="flex items-center gap-2 text-xs font-semibold text-slate-300">
                <Zap className="w-4 h-4 text-amber-400" />
                SHAP Explainability
              </div>
              <p className="text-[11px] text-slate-500">
                TreeExplainer feature attributions explain exactly which architectural factors drive ML risk scores.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Upload;
