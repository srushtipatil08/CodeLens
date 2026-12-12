import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    repository_name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    status = Column(String(50), default="COMPLETED", nullable=False)
    
    # Aggregated stats
    total_files = Column(Integer, default=0)
    total_loc = Column(Integer, default=0)
    health_score = Column(Float, default=100.0)
    
    critical_issues = Column(Integer, default=0)
    high_issues = Column(Integer, default=0)
    medium_issues = Column(Integer, default=0)
    low_issues = Column(Integer, default=0)
    
    avg_complexity = Column(Float, default=0.0)
    max_complexity = Column(Float, default=0.0)
    avg_maintainability_index = Column(Float, default=100.0)
    
    # ML Summary
    ml_model_used = Column(String(100), default="Baseline Heuristic Model")
    overall_predicted_risk = Column(String(50), default="LOW")
    high_risk_files_count = Column(Integer, default=0)

    # Relationships
    files = relationship("FileRecord", back_populates="analysis", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="analysis", cascade="all, delete-orphan")
    metrics = relationship("Metric", back_populates="analysis", cascade="all, delete-orphan")
    risk_predictions = relationship("RiskPrediction", back_populates="analysis", cascade="all, delete-orphan")
    failure_paths = relationship("FailurePath", back_populates="analysis", cascade="all, delete-orphan")
    architecture_recommendations = relationship("ArchitectureRecommendation", back_populates="analysis", cascade="all, delete-orphan")

class FileRecord(Base):
    __tablename__ = "files"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String(1000), nullable=False)
    
    loc = Column(Integer, default=0)
    lloc = Column(Integer, default=0)
    cyclomatic_complexity = Column(Float, default=1.0)
    max_nesting_depth = Column(Integer, default=0)
    function_count = Column(Integer, default=0)
    class_count = Column(Integer, default=0)
    import_count = Column(Integer, default=0)
    efferent_coupling = Column(Integer, default=0)
    afferent_coupling = Column(Integer, default=0)
    maintainability_index = Column(Float, default=100.0)
    
    risk_score = Column(Float, default=0.0)
    risk_category = Column(String(20), default="LOW")
    source_code = Column(Text, nullable=True)  # Store code for Monaco viewer

    analysis = relationship("Analysis", back_populates="files")

class Finding(Base):
    __tablename__ = "findings"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String(1000), nullable=False)
    line = Column(Integer, nullable=False)
    col = Column(Integer, default=1)
    end_line = Column(Integer, nullable=True)
    
    category = Column(String(50), nullable=False)  # complexity, code_smell, security, architecture, scalability
    severity = Column(String(20), nullable=False)  # CRITICAL, HIGH, MEDIUM, LOW
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    technical_explanation = Column(Text, nullable=False)
    evidence = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=False)
    tool_source = Column(String(50), default="ast")  # ast, smell_detector, bandit, ruff, pylint

    analysis = relationship("Analysis", back_populates="findings")

class Metric(Base):
    __tablename__ = "metrics"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String(1000), nullable=False)
    metric_name = Column(String(100), nullable=False)
    metric_value = Column(Float, nullable=False)
    details_json = Column(JSON, nullable=True)

    analysis = relationship("Analysis", back_populates="metrics")

class RiskPrediction(Base):
    __tablename__ = "risk_predictions"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    file_path = Column(String(1000), nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_category = Column(String(20), nullable=False)  # LOW, MEDIUM, HIGH, CRITICAL
    model_name = Column(String(100), nullable=False)
    confidence = Column(Float, default=0.5)
    shap_explanation = Column(JSON, nullable=True)

    analysis = relationship("Analysis", back_populates="risk_predictions")

class FailurePath(Base):
    __tablename__ = "failure_paths"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    trigger_component = Column(String(255), nullable=False)
    bottleneck_type = Column(String(100), nullable=False)
    risk_level = Column(String(20), nullable=False)
    nodes = Column(JSON, nullable=False)  # React Flow nodes
    edges = Column(JSON, nullable=False)  # React Flow edges with labels/reasons

    analysis = relationship("Analysis", back_populates="failure_paths")

class ArchitectureRecommendation(Base):
    __tablename__ = "architecture_recommendations"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    analysis_id = Column(String(36), ForeignKey("analyses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    pattern_detected = Column(String(255), nullable=False)
    why_it_matters = Column(Text, nullable=False)
    engineering_principle = Column(String(255), nullable=False)
    recommendation_text = Column(Text, nullable=False)
    current_graph = Column(JSON, nullable=False)
    proposed_graph = Column(JSON, nullable=False)

    analysis = relationship("Analysis", back_populates="architecture_recommendations")
