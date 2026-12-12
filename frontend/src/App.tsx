import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Upload from './pages/Upload';
import Dashboard from './pages/Dashboard';
import CodeExplorer from './pages/CodeExplorer';
import Findings from './pages/Findings';
import FailureAnalysis from './pages/FailureAnalysis';
import ArchitectureAdvisor from './pages/ArchitectureAdvisor';
import History from './pages/History';
import ReportDownload from './pages/ReportDownload';
import ModelManagement from './pages/ModelManagement';

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Upload />} />
          <Route path="upload" element={<Upload />} />
          
          <Route path="dashboard/:id" element={<Dashboard />} />
          <Route path="dashboard" element={<Navigate to="/upload" replace />} />
          
          <Route path="code/:id" element={<CodeExplorer />} />
          <Route path="code" element={<Navigate to="/upload" replace />} />
          
          <Route path="findings/:id" element={<Findings />} />
          <Route path="findings" element={<Navigate to="/upload" replace />} />
          
          <Route path="failure/:id" element={<FailureAnalysis />} />
          <Route path="failure" element={<Navigate to="/upload" replace />} />
          
          <Route path="architecture/:id" element={<ArchitectureAdvisor />} />
          <Route path="architecture" element={<Navigate to="/upload" replace />} />
          
          <Route path="history" element={<History />} />
          
          <Route path="report/:id" element={<ReportDownload />} />
          <Route path="report" element={<Navigate to="/upload" replace />} />
          
          <Route path="model" element={<ModelManagement />} />
          <Route path="*" element={<Navigate to="/upload" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
