"""
SecureOps API Database Models
Comprehensive schema supporting OpenAPI v0.22 MVP endpoints
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import uuid
import hashlib

db = SQLAlchemy()

# ============================================================================
# HELPER: Many-to-Many Tables
# ============================================================================

user_system_access = db.Table(
    'user_system_access',
    db.Column('user_id', db.String(36), db.ForeignKey('users.id'), primary_key=True),
    db.Column('system_id', db.String(36), db.ForeignKey('systems.id'), primary_key=True)
)

# ============================================================================
# USER & AUTHENTICATION MODELS
# ============================================================================

class User(db.Model):
    """User model with role-based access control"""
    __tablename__ = 'users'
    
    # Primary Key & Identity
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    full_name = db.Column(db.String(255))
    
    # Role & Permissions
    role = db.Column(db.String(20), default='CTV', nullable=False)  # CTV, L2, L3, L4, ADMIN
    is_active = db.Column(db.Boolean, default=True)
    
    # System Access (Many-to-Many)
    assigned_systems = db.relationship(
        'System',
        secondary=user_system_access,
        backref=db.backref('users', lazy='dynamic')
    )
    
    # Relationships
    tasks_assigned = db.relationship('Task', backref='assigned_user', lazy=True)
    investigations = db.relationship('Investigation', backref='investigator', lazy=True)
    l1_works = db.relationship('L1Work', backref='created_by_user', lazy=True)
    
    # Audit Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    def get_permissions(self):
        """Return permission list for role"""
        permissions_map = {
            'CTV': [
                'task.read', 'task.write', 'task.assess',
                'evidence.read', 'evidence.upload', 'evidence.download',
                'investigation.read', 'knowledge.read'
            ],
            'L2': [
                'task.read', 'task.write', 'task.assess',
                'evidence.read', 'evidence.upload', 'evidence.download',
                'investigation.read', 'investigation.write',
                'knowledge.read'
            ],
            'L3': [
                'task.read', 'task.write', 'task.assess', 'task.manage',
                'evidence.read', 'evidence.upload', 'evidence.download',
                'investigation.read', 'investigation.write', 'investigation.manage',
                'l1work.read', 'l1work.write', 'l1work.manage',
                'knowledge.read', 'knowledge.write'
            ],
            'L4': [
                'task.read', 'task.write', 'task.assess', 'task.manage', 'task.delete',
                'evidence.read', 'evidence.upload', 'evidence.download', 'evidence.delete',
                'investigation.read', 'investigation.write', 'investigation.manage', 'investigation.delete',
                'l1work.read', 'l1work.write', 'l1work.manage', 'l1work.delete',
                'knowledge.read', 'knowledge.write', 'knowledge.publish',
                'audit.read', 'report.read'
            ],
            'ADMIN': [
                '*'  # All permissions
            ]
        }
        return permissions_map.get(self.role, [])
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'fullName': self.full_name,
            'role': self.role,
            'isActive': self.is_active,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'lastLogin': self.last_login.isoformat() if self.last_login else None
        }


# ============================================================================
# SYSTEM & CONFIGURATION MODELS
# ============================================================================

class System(db.Model):
    """System model - represents a security system/asset group"""
    __tablename__ = 'systems'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    
    # Sensitivity Level: Public, Internal, Confidential, Top Secret
    sensitivity_level = db.Column(db.String(50), default='Confidential')
    
    # Status
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    tasks = db.relationship('Task', backref='system', lazy=True, cascade='all, delete-orphan')
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'sensitivityLevel': self.sensitivity_level,
            'isActive': self.is_active,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


# ============================================================================
# TASK & EVIDENCE MODELS (Core)
# ============================================================================

class Task(db.Model):
    """Task model - represents a work item/incident"""
    __tablename__ = 'tasks'
    
    # Primary Key
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Task Content
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    
    # Task Status & Priority
    status = db.Column(
        db.String(50),
        default='pending',
        nullable=False
    )  # pending, in_progress, completed, cancelled
    priority = db.Column(db.String(20), default='medium')  # low, medium, high, critical
    
    # Assignment & System Context
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'), nullable=False, index=True)
    assigned_to = db.Column(db.String(36), db.ForeignKey('users.id'), index=True)
    
    # Assessment (CTV findings)
    assessment = db.Column(db.Text)
    
    # Concurrency Control (P0-04: ETag/If-Match support)
    version = db.Column(db.Integer, default=1)  # Increment on each update
    
    # Snapshot Watermark (P0-04: Track updates seen by CTV)
    ctv_da_xem_cap_nhat_luc = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    evidences = db.relationship('Evidence', backref='task', lazy=True, cascade='all, delete-orphan')
    investigations = db.relationship('Investigation', backref='task', lazy=True, cascade='all, delete-orphan')
    l1_works = db.relationship('L1Work', backref='task', lazy=True, cascade='all, delete-orphan')
    
    # Audit Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, index=True)
    
    def to_dict(self, include_evidences=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'systemId': self.system_id,
            'assignedTo': self.assigned_to,
            'assessment': self.assessment,
            'version': self.version,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None
        }
        if include_evidences:
            data['evidences'] = [e.to_dict() for e in self.evidences]
        return data


class Evidence(db.Model):
    """Evidence model - represents proof/findings collected for investigation"""
    __tablename__ = 'evidence'  # Changed from 'evidences'
    
    # Primary Key
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Context (many-to-many with tasks via task_evidence table)
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'), nullable=False, index=True)
    
    # Evidence Type (FK to evidence_types table)
    evidence_type_id = db.Column(db.String(36), db.ForeignKey('evidence_types.id'), nullable=False, index=True)
    
    # Evidence Content
    content = db.Column(db.Text)
    
    # File Metadata
    display_name = db.Column(db.String(255))  # Changed from file_name
    file_path = db.Column(db.String(1024))  # Local path or S3 key
    file_size_bytes = db.Column(db.Integer)
    mime_type = db.Column(db.String(100))
    sha256_checksum = db.Column(db.String(64), index=True)  # Changed from sha256_hash
    
    # Source/Provenance
    l1_work_item_id = db.Column(db.String(36), db.ForeignKey('l1_work_items.id'), nullable=True)  # Changed from l1_work_id
    source = db.Column(db.String(50), default='manual')  # manual, l1_work_item, sync_run, api
    
    # Optional Context
    component_id = db.Column(db.String(36), db.ForeignKey('system_components.id'), nullable=True)
    collected_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    sync_run_id = db.Column(db.String(36), db.ForeignKey('sync_runs.id'), nullable=True)
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'systemId': self.system_id,
            'evidenceTypeId': self.evidence_type_id,
            'content': self.content,
            'displayName': self.display_name,
            'fileSizeBytes': self.file_size_bytes,
            'mimeType': self.mime_type,
            'sha256Checksum': self.sha256_checksum,
            'source': self.source,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


# ============================================================================
# EVIDENCE UPLOAD SESSION - REMOVED (No longer used in normalized schema)
# ============================================================================
# Class EvidenceUploadSession removed - upload mechanism changed in new schema

# ============================================================================
# INVESTIGATION MODELS - REPLACED
# ============================================================================
# Class Investigation removed - replaced by EventChain, ObservedEvent, AssessmentEvent
# Class InvestigationCheck kept but needs schema update


class EvidenceExcerpt(db.Model):
    """Evidence Excerpt - extracted/highlighted portion of evidence"""
    __tablename__ = 'evidence_excerpts'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Composite FK to task_evidence (task_id, evidence_id)
    task_id = db.Column(db.String(36), nullable=False, index=True)
    evidence_id = db.Column(db.String(36), nullable=False, index=True)
    
    # Automatic generation flag
    is_automatic = db.Column(db.Integer, nullable=True)  # NULL or value > 0
    
    # Line reference (for text-based evidence)
    from_line = db.Column(db.Integer, nullable=True)  # Changed from line_start
    to_line = db.Column(db.Integer, nullable=True)    # Changed from line_end
    
    # Time reference (for time-series evidence)
    from_at = db.Column(db.DateTime, nullable=True)
    to_at = db.Column(db.DateTime, nullable=True)
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'evidenceId': self.evidence_id,
            'isAutomatic': self.is_automatic,
            'fromLine': self.from_line,
            'toLine': self.to_line,
            'fromAt': self.from_at.isoformat() if self.from_at else None,
            'toAt': self.to_at.isoformat() if self.to_at else None,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


# ============================================================================
# L1 WORK MODELS (Level 1 Work Requests)
# ============================================================================

class L1WorkItem(db.Model):
    """L1 Work Item - represents work to be done at system level"""
    __tablename__ = 'l1_work_items'  # Changed from 'l1_works'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Context
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), nullable=False, index=True)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)  # Changed from created_by_id
    
    # Work Details
    title = db.Column(db.String(255), nullable=False)
    
    # Status
    status = db.Column(db.String(50), default='pending')  # pending, assigned, in_progress, completed, cancelled
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'title': self.title,
            'status': self.status,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


# ============================================================================
# KNOWLEDGE MODELS
# ============================================================================

class SystemKnowledge(db.Model):
    """Knowledge base item - reusable information/procedures"""
    __tablename__ = 'system_knowledge'  # Changed from 'knowledge'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Content
    type = db.Column(db.String(100), nullable=False)  # procedure, guideline, pattern, technique
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text, nullable=False)
    
    # Sensitivity & Access Control
    sensitivity = db.Column(db.String(50), default='Confidential')  # Public, Internal, Confidential, TopSecret
    
    # Lifecycle
    is_published = db.Column(db.Boolean, default=False)
    effectiveFrom = db.Column(db.DateTime)
    effectiveTo = db.Column(db.DateTime)
    verifiedAt = db.Column(db.DateTime)
    
    # Relationships
    sources = db.relationship('KnowledgeSource', backref='knowledge', lazy=True, cascade='all, delete-orphan')
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'title': self.title,
            'content': self.content,
            'sensitivity': self.sensitivity,
            'is_published': self.is_published,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class KnowledgeSource(db.Model):
    """Source reference for SystemKnowledge items"""
    __tablename__ = 'knowledge_sources'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    knowledge_id = db.Column(db.String(36), db.ForeignKey('system_knowledge.id'), nullable=False)  # Updated FK
    
    # Source Info
    source_type = db.Column(db.String(100))  # documentation, blog, tool, system, observation
    source_ref = db.Column(db.String(255))  # URL, document ID, etc
    title = db.Column(db.String(255))
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'source_type': self.source_type,
            'source_ref': self.source_ref,
            'title': self.title
        }


class IdempotencyKey(db.Model):
    """Store idempotency keys to prevent duplicate operations (DEC-06)"""
    __tablename__ = 'idempotency_keys'
    
    id = db.Column(db.String(36), primary_key=True)
    
    # Request Identity
    method = db.Column(db.String(10), nullable=False)  # POST, PUT, DELETE
    path = db.Column(db.String(1024), nullable=False)
    
    # Response Caching
    response_status = db.Column(db.Integer)
    response_body = db.Column(db.JSON)
    
    # TTL
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime, default=lambda: datetime.utcnow() + timedelta(hours=24))
    
    def is_expired(self):
        return datetime.utcnow() > self.expires_at


class AuditLog(db.Model):
    """Audit trail for compliance & debugging"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Action Identity
    user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=True)
    action = db.Column(db.String(255), nullable=False)  # task.create, evidence.upload, etc
    resource_type = db.Column(db.String(100))  # task, evidence, investigation
    resource_id = db.Column(db.String(36))
    
    # Request Details
    method = db.Column(db.String(10))  # GET, POST, PUT, DELETE
    path = db.Column(db.String(1024))
    ip_address = db.Column(db.String(45))  # IPv4 or IPv6
    user_agent = db.Column(db.String(1024))
    
    # Result
    status_code = db.Column(db.Integer)
    error_message = db.Column(db.Text)
    
    # Audit
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action': self.action,
            'resource_type': self.resource_type,
            'resource_id': self.resource_id,
            'status_code': self.status_code,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


# ============================================================================
# NEW NORMALIZED SCHEMA MODELS
# ============================================================================

class Customer(db.Model):
    """Customer/Bank model"""
    __tablename__ = 'customers'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    display_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'displayName': self.display_name,
            'createdAt': self.created_at.isoformat() if self.created_at else None,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None
        }


class TaskType(db.Model):
    """Task type (INCIDENT, CHANGE, etc.)"""
    __tablename__ = 'task_types'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = db.Column(db.String(50), nullable=False, unique=True)
    display_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'displayName': self.display_name
        }


class Technology(db.Model):
    """Technology stack (Java, PostgreSQL, etc.)"""
    __tablename__ = 'technologies'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    display_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'displayName': self.display_name
        }


class EvidenceType(db.Model):
    """Evidence type classification"""
    __tablename__ = 'evidence_types'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    display_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'displayName': self.display_name
        }


class TaskEvidence(db.Model):
    """Many-to-many relationship between tasks and evidence"""
    __tablename__ = 'task_evidence'
    
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), primary_key=True, nullable=False)
    evidence_id = db.Column(db.String(36), db.ForeignKey('evidence.id'), primary_key=True, nullable=False)
    
    def to_dict(self):
        return {
            'taskId': self.task_id,
            'evidenceId': self.evidence_id
        }


class SystemComponent(db.Model):
    """System component (server, database, service, etc.)"""
    __tablename__ = 'system_components'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'), nullable=False, index=True)
    technology_id = db.Column(db.String(36), db.ForeignKey('technologies.id'), nullable=False)
    display_name = db.Column(db.String(255), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'systemId': self.system_id,
            'technologyId': self.technology_id,
            'displayName': self.display_name,
            'updatedAt': self.updated_at.isoformat() if self.updated_at else None
        }


class SystemTechnology(db.Model):
    """Many-to-many relationship between systems and technologies"""
    __tablename__ = 'system_technologies'
    
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'), primary_key=True, nullable=False)
    technology_id = db.Column(db.String(36), db.ForeignKey('technologies.id'), primary_key=True, nullable=False)
    
    def to_dict(self):
        return {
            'systemId': self.system_id,
            'technologyId': self.technology_id
        }


class Assessment(db.Model):
    """Assessment/evaluation of a task"""
    __tablename__ = 'assessments'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), nullable=False, index=True)
    content = db.Column(db.Text, nullable=False)
    creation_source = db.Column(db.String(50), nullable=False)
    confirmed_by_collaborator_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'content': self.content,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class SourceSystemIdentifier(db.Model):
    """Source system integration identifiers"""
    __tablename__ = 'source_system_identifiers'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'), nullable=False)
    integration_id = db.Column(db.String(36), db.ForeignKey('integrations.id'), nullable=False)
    source_code = db.Column(db.String(255), nullable=False)
    source_name = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'systemId': self.system_id,
            'integrationId': self.integration_id,
            'sourceCode': self.source_code,
            'sourceName': self.source_name
        }


class Integration(db.Model):
    """External system integration"""
    __tablename__ = 'integrations'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(200), nullable=False)
    connection_type = db.Column(db.String(50), nullable=False)
    endpoint = db.Column(db.Text, nullable=False)
    config_json = db.Column(db.JSON)
    credential_ref = db.Column(db.String(500))
    status = db.Column(db.String(20), nullable=False, default='ACTIVE')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_by_user_id = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'connectionType': self.connection_type,
            'status': self.status
        }


class SyncRun(db.Model):
    """Synchronization run"""
    __tablename__ = 'sync_runs'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    integration_id = db.Column(db.String(36), db.ForeignKey('integrations.id'), nullable=False)
    status = db.Column(db.String(30), nullable=False)
    started_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    ended_at = db.Column(db.DateTime)
    records_read = db.Column(db.BigInteger, nullable=False, default=0)
    records_imported = db.Column(db.BigInteger, nullable=False, default=0)
    records_skipped = db.Column(db.BigInteger, nullable=False, default=0)
    error_count = db.Column(db.BigInteger, nullable=False, default=0)
    
    def to_dict(self):
        return {
            'id': self.id,
            'integrationId': self.integration_id,
            'status': self.status,
            'startedAt': self.started_at.isoformat() if self.started_at else None
        }


class SyncError(db.Model):
    """Synchronization error"""
    __tablename__ = 'sync_errors'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    sync_run_id = db.Column(db.String(36), db.ForeignKey('sync_runs.id'), nullable=False)
    error_type = db.Column(db.String(100), nullable=False)
    source_record_reference = db.Column(db.String(500))
    error_details = db.Column(db.Text, nullable=False)
    system_id = db.Column(db.String(36), db.ForeignKey('systems.id'))
    customer_id = db.Column(db.String(36), db.ForeignKey('customers.id'))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'syncRunId': self.sync_run_id,
            'errorType': self.error_type,
            'errorDetails': self.error_details,
            'createdAt': self.created_at.isoformat() if self.created_at else None
        }


class ObservedEvent(db.Model):
    """Observed event in system"""
    __tablename__ = 'observed_events'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    evidence_excerpt_id = db.Column(db.String(36), db.ForeignKey('evidence_excerpts.id'), nullable=False)
    component_id = db.Column(db.String(36), db.ForeignKey('system_components.id'))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'evidenceExcerptId': self.evidence_excerpt_id,
            'componentId': self.component_id
        }


class EventChain(db.Model):
    """Event chain for incident"""
    __tablename__ = 'event_chains'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), nullable=False)
    suspected_start_event_id = db.Column(db.String(36), db.ForeignKey('observed_events.id'))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'suspectedStartEventId': self.suspected_start_event_id
        }


class EventChainDetail(db.Model):
    """Event chain detail"""
    __tablename__ = 'event_chain_details'
    
    event_chain_id = db.Column(db.String(36), db.ForeignKey('event_chains.id'), primary_key=True, nullable=False)
    observed_event_id = db.Column(db.String(36), db.ForeignKey('observed_events.id'), primary_key=True, nullable=False)
    sequence_number = db.Column(db.Integer, nullable=False)
    
    def to_dict(self):
        return {
            'eventChainId': self.event_chain_id,
            'observedEventId': self.observed_event_id,
            'sequenceNumber': self.sequence_number
        }


class AssessmentEvent(db.Model):
    """Assessment event relationship"""
    __tablename__ = 'assessment_events'
    
    assessment_id = db.Column(db.String(36), db.ForeignKey('assessments.id'), primary_key=True, nullable=False)
    observed_event_id = db.Column(db.String(36), db.ForeignKey('observed_events.id'), primary_key=True, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'assessmentId': self.assessment_id,
            'observedEventId': self.observed_event_id
        }


class ComponentDependency(db.Model):
    """Component dependency mapping"""
    __tablename__ = 'component_dependencies'
    
    source_component_id = db.Column(db.String(36), db.ForeignKey('system_components.id'), primary_key=True, nullable=False)
    target_component_id = db.Column(db.String(36), db.ForeignKey('system_components.id'), primary_key=True, nullable=False)
    
    def to_dict(self):
        return {
            'sourceComponentId': self.source_component_id,
            'targetComponentId': self.target_component_id
        }


class InvestigationCheck(db.Model):
    """Investigation check"""
    __tablename__ = 'investigation_checks'
    
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = db.Column(db.String(36), db.ForeignKey('tasks.id'), nullable=False)
    l1_work_item_id = db.Column(db.String(36), db.ForeignKey('l1_work_items.id'))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'taskId': self.task_id,
            'l1WorkItemId': self.l1_work_item_id
        }
