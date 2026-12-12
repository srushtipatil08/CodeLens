export interface Finding {
  id: string;
  file_path: string;
  line: number;
  col: number;
  end_line?: number;
  category: 'complexity' | 'code_smell' | 'security' | 'architecture' | 'scalability' | 'syntax_error' | string;
  severity: 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW';
  title: string;
  description: string;
  technical_explanation: string;
  evidence?: string;
  recommendation: string;
  tool_source: string;
}

export interface FileRecord {
  id: string;
  file_path: string;
  loc: number;
  lloc: number;
  cyclomatic_complexity: number;
  max_nesting_depth: number;
  function_count: number;
  class_count: number;
  import_count: number;
  efferent_coupling: number;
  afferent_coupling: number;
  maintainability_index: number;
  risk_score: number;
  risk_category: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  source_code?: string;
  findings?: Finding[];
}

export interface ShapContribution {
  feature: string;
  display_name: string;
  feature_value: number;
  contribution: number;
  impact: 'INCREASES_RISK' | 'REDUCES_RISK' | 'NEUTRAL';
  explanation: string;
}

export interface ShapExplanation {
  base_value: number;
  prediction: number;
  is_fallback: boolean;
  top_positive: ShapContribution[];
  top_negative: ShapContribution[];
  summary_text: string;
}

export interface RiskPrediction {
  id: string;
  file_path: string;
  risk_score: number;
  risk_category: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  model_name: string;
  confidence: number;
  shap_explanation?: ShapExplanation;
}

export interface FailurePath {
  id: string;
  title: string;
  description: string;
  trigger_component: string;
  bottleneck_type: string;
  risk_level: string;
  nodes: any[];
  edges: any[];
}

export interface ArchitectureRecommendation {
  id: string;
  title: string;
  pattern_detected: string;
  why_it_matters: string;
  engineering_principle: string;
  recommendation_text: string;
  current_graph: {
    nodes: any[];
    edges: any[];
  };
  proposed_graph: {
    nodes: any[];
    edges: any[];
  };
}

export interface WorkloadScenarioResult {
  request_count: number;
  estimated_db_operations: number;
  estimated_io_operations: number;
  latency_risk_score: number;
  risk_tier: string;
  projected_degradation: string;
  bottlenecks: string[];
  notes: string;
}

export interface ScalabilitySimulation {
  scenarios: WorkloadScenarioResult[];
  primary_bottleneck: string;
  recommendation_summary: string;
  is_heuristic_simulation: boolean;
}

export interface AnalysisSummary {
  id: string;
  repository_name: string;
  created_at: string;
  status: string;
  total_files: number;
  total_loc: number;
  health_score: number;
  critical_issues: number;
  high_issues: number;
  medium_issues: number;
  low_issues: number;
  avg_complexity: number;
  max_complexity: number;
  avg_maintainability_index: number;
  ml_model_used: string;
  overall_predicted_risk: string;
  high_risk_files_count: number;
}

export interface AnalysisDetail extends AnalysisSummary {
  files: FileRecord[];
  findings: Finding[];
  risk_predictions: RiskPrediction[];
  failure_paths: FailurePath[];
  architecture_recommendations: ArchitectureRecommendation[];
}

export interface MLStatus {
  model_trained: boolean;
  model_name: string;
  model_type: string;
  status_message: string;
  dataset_type?: string;
  label_source?: string;
  is_heuristic_evaluation?: boolean;
  disclaimer?: string;
  metrics?: {
    accuracy: number;
    precision: number;
    recall: number;
    f1_score: number;
    roc_auc?: number;
    confusion_matrix: number[][];
  };
  feature_importances?: Record<string, number>;
}
