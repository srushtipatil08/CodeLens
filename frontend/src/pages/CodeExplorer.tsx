import React, { useEffect, useState, useRef } from 'react';
import { useParams } from 'react-router-dom';
import Editor, { OnMount } from '@monaco-editor/react';
import {
  FileCode,
  Folder,
  ChevronRight,
  AlertTriangle,
  Lightbulb,
  ExternalLink,
  ShieldAlert,
  Search,
  CheckCircle2
} from 'lucide-react';
import api from '../services/api';
import { FileRecord, Finding } from '../types';
import SeverityBadge from '../components/common/SeverityBadge';

export const CodeExplorer: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [files, setFiles] = useState<FileRecord[]>([]);
  const [selectedFile, setSelectedFile] = useState<FileRecord | null>(null);
  const [selectedFinding, setSelectedFinding] = useState<Finding | null>(null);
  const [loading, setLoading] = useState(true);
  const [fileFilter, setFileFilter] = useState('');
  
  const editorRef = useRef<any>(null);
  const monacoRef = useRef<any>(null);

  useEffect(() => {
    const loadFiles = async () => {
      if (!id) return;
      try {
        setLoading(true);
        const res = await api.getFiles(id);
        setFiles(res);
        if (res.length > 0) {
          // Fetch full detail for the first file
          const fullFile = await api.getFileDetail(id, res[0].id);
          setSelectedFile(fullFile);
          if (fullFile.findings && fullFile.findings.length > 0) {
            setSelectedFinding(fullFile.findings[0]);
          }
        }
      } catch (err) {
        console.error('Failed to load files:', err);
      } finally {
        setLoading(false);
      }
    };
    loadFiles();
  }, [id]);

  const handleSelectFile = async (fileRec: FileRecord) => {
    if (!id) return;
    try {
      const full = await api.getFileDetail(id, fileRec.id);
      setSelectedFile(full);
      if (full.findings && full.findings.length > 0) {
        setSelectedFinding(full.findings[0]);
        jumpToLine(full.findings[0].line);
      } else {
        setSelectedFinding(null);
      }
    } catch (err) {
      console.error('Failed to load file details:', err);
    }
  };

  const handleEditorMount: OnMount = (editor, monaco) => {
    editorRef.current = editor;
    monacoRef.current = monaco;

    // Apply markers if findings exist
    updateEditorDecorations();
  };

  const updateEditorDecorations = () => {
    if (!editorRef.current || !monacoRef.current || !selectedFile?.findings) return;

    const monaco = monacoRef.current;
    const model = editorRef.current.getModel();
    if (!model) return;

    const markers = selectedFile.findings.map((f) => {
      let severity = monaco.MarkerSeverity.Info;
      if (f.severity === 'CRITICAL' || f.severity === 'HIGH') {
        severity = monaco.MarkerSeverity.Error;
      } else if (f.severity === 'MEDIUM') {
        severity = monaco.MarkerSeverity.Warning;
      }

      return {
        startLineNumber: f.line,
        startColumn: f.col || 1,
        endLineNumber: f.end_line || f.line,
        endColumn: 100,
        message: `[${f.severity}] ${f.title}: ${f.description}`,
        severity: severity,
      };
    });

    monaco.editor.setModelMarkers(model, 'codelens-linter', markers);
  };

  useEffect(() => {
    updateEditorDecorations();
  }, [selectedFile]);

  const jumpToLine = (lineNumber: number) => {
    if (editorRef.current) {
      editorRef.current.revealLineInCenter(lineNumber);
      editorRef.current.setPosition({ lineNumber: lineNumber, column: 1 });
    }
  };

  const filteredFiles = files.filter(f => f.file_path.toLowerCase().includes(fileFilter.toLowerCase()));

  return (
    <div className="h-[calc(100vh-6.5rem)] flex flex-col space-y-4">
      {/* Top bar info */}
      <div className="flex items-center justify-between bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5">
        <div className="flex items-center gap-2 text-xs text-slate-300">
          <FileCode className="w-4 h-4 text-blue-400" />
          <span className="font-semibold text-slate-200">{selectedFile?.file_path || 'No file selected'}</span>
          {selectedFile && (
            <span className="text-slate-500 font-mono text-[11px]">
              ({selectedFile.loc} LOC | Complexity: {selectedFile.cyclomatic_complexity} | Maintainability: {selectedFile.maintainability_index})
            </span>
          )}
        </div>

        {selectedFile?.risk_category && (
          <div className="flex items-center gap-2 text-xs">
            <span className="text-slate-400">Risk Tier:</span>
            <SeverityBadge severity={selectedFile.risk_category} size="sm" />
          </div>
        )}
      </div>

      {/* Tri-Pane Code Explorer */}
      <div className="flex-1 grid grid-cols-12 gap-4 min-h-0">
        {/* Left Pane: File Tree */}
        <div className="col-span-3 bg-slate-900 border border-slate-800 rounded-xl flex flex-col overflow-hidden">
          <div className="p-3 border-b border-slate-800">
            <div className="relative">
              <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-500" />
              <input
                type="text"
                placeholder="Search files..."
                value={fileFilter}
                onChange={(e) => setFileFilter(e.target.value)}
                className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-8 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-600 focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-2 space-y-1">
            {filteredFiles.map((f) => {
              const isSelected = selectedFile?.id === f.id;
              const hasCritical = f.risk_category === 'CRITICAL';
              return (
                <button
                  key={f.id}
                  onClick={() => handleSelectFile(f)}
                  className={`w-full flex items-center justify-between text-left px-2.5 py-1.5 rounded-lg text-xs transition-colors ${
                    isSelected
                      ? 'bg-blue-600/20 text-blue-300 border border-blue-500/30'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                  }`}
                >
                  <div className="flex items-center gap-2 truncate">
                    <FileCode className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                    <span className="truncate">{f.file_path}</span>
                  </div>
                  {f.risk_category !== 'LOW' && (
                    <span
                      className={`text-[10px] px-1.5 py-0.2 rounded font-mono shrink-0 ${
                        hasCritical ? 'bg-red-950 text-red-400' : 'bg-amber-950 text-amber-400'
                      }`}
                    >
                      {f.risk_category[0]}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
        </div>

        {/* Center Pane: Monaco Editor */}
        <div className="col-span-6 bg-slate-900 border border-slate-800 rounded-xl overflow-hidden flex flex-col">
          <div className="flex-1">
            <Editor
              height="100%"
              defaultLanguage="python"
              theme="vs-dark"
              value={selectedFile?.source_code || '# Select a file to inspect'}
              options={{
                readOnly: true,
                minimap: { enabled: true },
                fontSize: 12,
                scrollBeyondLastLine: false,
                lineNumbers: 'on',
                automaticLayout: true,
                glyphMargin: true,
                renderLineHighlight: 'all',
              }}
              onMount={handleEditorMount}
            />
          </div>
        </div>

        {/* Right Pane: Finding Details & Line Markers */}
        <div className="col-span-3 bg-slate-900 border border-slate-800 rounded-xl flex flex-col overflow-hidden">
          <div className="p-3 border-b border-slate-800 flex items-center justify-between">
            <div className="flex items-center gap-2 text-xs font-semibold text-slate-200">
              <AlertTriangle className="w-4 h-4 text-amber-400" />
              <span>File Findings ({selectedFile?.findings?.length || 0})</span>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-3 space-y-3">
            {selectedFile?.findings && selectedFile.findings.length > 0 ? (
              selectedFile.findings.map((finding) => {
                const isSelected = selectedFinding?.id === finding.id;
                return (
                  <div
                    key={finding.id}
                    onClick={() => {
                      setSelectedFinding(finding);
                      jumpToLine(finding.line);
                    }}
                    className={`p-3 rounded-xl border text-xs cursor-pointer transition-all ${
                      isSelected
                        ? 'bg-blue-950/40 border-blue-600 shadow-md shadow-blue-950/50'
                        : 'bg-slate-950/60 border-slate-800/80 hover:border-slate-700'
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <SeverityBadge severity={finding.severity} size="sm" />
                      <span className="font-mono text-[11px] text-blue-400 bg-blue-500/10 px-1.5 py-0.5 rounded border border-blue-500/20">
                        Line {finding.line}
                      </span>
                    </div>

                    <h4 className="font-semibold text-slate-200 text-xs mt-1">
                      {finding.title}
                    </h4>
                    <p className="text-slate-400 text-[11px] mt-1 leading-relaxed">
                      {finding.description}
                    </p>

                    {isSelected && (
                      <div className="mt-3 pt-3 border-t border-slate-800 space-y-2 text-[11px]">
                        <div>
                          <span className="font-semibold text-slate-300">Technical Rationale:</span>
                          <p className="text-slate-400 mt-0.5 leading-relaxed">
                            {finding.technical_explanation}
                          </p>
                        </div>

                        {finding.evidence && (
                          <div>
                            <span className="font-semibold text-slate-300">Source Evidence:</span>
                            <pre className="mt-1 p-2 bg-slate-900 border border-slate-800 rounded font-mono text-[10px] text-amber-300 overflow-x-auto">
                              {finding.evidence}
                            </pre>
                          </div>
                        )}

                        <div className="p-2 bg-blue-950/30 border border-blue-900/40 rounded-lg">
                          <div className="flex items-center gap-1.5 text-blue-300 font-semibold text-[11px]">
                            <Lightbulb className="w-3.5 h-3.5 text-amber-400" />
                            <span>Recommended Remediation</span>
                          </div>
                          <p className="text-slate-300 text-[10px] mt-1 leading-relaxed">
                            {finding.recommendation}
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })
            ) : (
              <div className="text-center py-12 space-y-2 text-slate-500">
                <CheckCircle2 className="w-8 h-8 text-emerald-400/80 mx-auto" />
                <p className="text-xs">No code smells or security issues detected in this file.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default CodeExplorer;
