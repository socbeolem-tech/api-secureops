# Ánh Xạ Bảng Cũ → Bảng Mới (Schema Chuẩn Hóa)

## Danh Sách Ánh Xạ Chi Tiết

### 1. BẢNG CHÍNH (ĐÃ CÓ TRONG MODELS.PY CŨ)

| Bảng Cũ | Bảng Mới | Ghi Chú |
|---------|---------|---------|
| `users` | `users` | ✅ Không thay đổi |
| `systems` | `systems` | ✅ Không thay đổi |
| `tasks` | `tasks` | ✅ Không thay đổi |
| `evidences` | `evidence` | ⚠️ Đổi tên từ số nhiều → số ít, cấu trúc có thay đổi |
| `evidence_upload_sessions` | ❌ KHÔNG CÓ | ❌ Bảng này bị xóa trong schema mới |
| `investigations` | ❌ KHÔNG CÓ | ❌ Thay thế bằng `event_chains`, `observed_events`, `assessment_events` |
| `investigation_checks` | `investigation_checks` | ✅ Giữ nguyên |
| `evidence_excerpts` | `evidence_excerpts` | ✅ Giữ nguyên nhưng cấu trúc cột khác |
| `l1_works` | `l1_work_items` | ⚠️ Đổi tên |
| `knowledge` | `system_knowledge` | ⚠️ Đổi tên, cơ chế khác |
| `knowledge_sources` | `knowledge_sources` | ✅ Giữ nguyên |
| `audit_logs` | `audit_logs` | ✅ Không thay đổi |
| `idempotency_keys` | ❌ KHÔNG CÓ | ❌ Bảng này bị xóa trong schema mới |

### 2. BẢNG MỚI (KHÔNG CÓ TRONG MODELS.PY CŨ)

| Bảng Mới | Mô Tả | Cần Tạo Model |
|---------|-------|----------------|
| `customers` | Khách hàng (giốc gọi là `banks`) | ✅ Cần tạo |
| `assessments` | Nhận định, đánh giá sự cố | ✅ Cần tạo |
| `collaborator_skills` | Kỹ năng của nhân viên hỗ trợ | ✅ Cần tạo |
| `component_dependencies` | Phụ thuộc giữa các thành phần hệ thống | ✅ Cần tạo |
| `customer_updates` | Cập nhật cho khách hàng | ✅ Cần tạo |
| `event_chain_details` | Chi tiết chuỗi sự kiện | ✅ Cần tạo |
| `event_chains` | Chuỗi sự kiện (thay `investigations`) | ✅ Cần tạo |
| `evidence_types` | Loại chứng cứ | ✅ Cần tạo |
| `incident_details` | Chi tiết sự cố | ✅ Cần tạo |
| `observed_events` | Sự kiện quan sát được | ✅ Cần tạo |
| `source_system_identifiers` | Định danh nguồn từ hệ thống ngoài | ✅ Cần tạo |
| `system_components` | Thành phần hệ thống (máy chủ, DB, v.v) | ✅ Cần tạo |
| `system_technologies` | Công nghệ sử dụng (Java, PostgreSQL, v.v) | ✅ Cần tạo |
| `technologies` | Danh sách công nghệ | ✅ Cần tạo |
| `task_evidence` | Liên kết task ↔ evidence (many-to-many) | ✅ Cần tạo |
| `task_types` | Loại task | ✅ Cần tạo |
| `execution_records` | Bản ghi thực thi lệnh | ✅ Cần tạo |
| `execution_steps` | Bước thực thi | ✅ Cần tạo |
| `assessment_events` | Liên kết assessment ↔ observed_events | ✅ Cần tạo |
| `shift_configurations` | Cấu hình ca làm việc | ✅ Cần tạo |
| `email_configurations` | Cấu hình email | ✅ Cần tạo |
| `email_templates` | Mẫu email | ✅ Cần tạo |
| `integrations` | Tích hợp hệ thống ngoài | ✅ Cần tạo |
| `sync_errors` | Lỗi đồng bộ | ✅ Cần tạo |
| `sync_runs` | Lần chạy đồng bộ | ✅ Cần tạo |
| `shift_assignments` | Phân công ca làm việc | ✅ Cần tạo |
| `duty_schedules` | Lịch trực | ✅ Cần tạo |
| `collaborator_availability` | Tính sẵn có của nhân viên | ✅ Cần tạo |
| `shift_change_requests` | Yêu cầu đổi ca | ✅ Cần tạo |

### 3. CỘT CÓ THAY ĐỔI

#### Bảng `evidence` (cũ: `evidences`)

| Cột Cũ | Cột Mới | Thay Đổi |
|--------|--------|---------|
| `id` | `id` | ✅ Không thay đổi (UUID) |
| `task_id` | ~~`task_id`~~ | ❌ Xóa! Bây giờ dùng bảng `task_evidence` (many-to-many) |
| `content` | `content` | ✅ Không thay đổi |
| `evidence_type` | `evidence_type_id` | ⚠️ Thay từ VARCHAR → FK tới bảng `evidence_types` |
| `file_name` | `display_name` | ⚠️ Đổi tên cột |
| `file_path` | `file_path` | ✅ Không thay đổi |
| `file_size_bytes` | `file_size_bytes` | ✅ Không thay đổi |
| `mime_type` | `mime_type` | ✅ Không thay đổi |
| `sha256_hash` | `sha256_checksum` | ⚠️ Đổi tên cột |
| `upload_id` | ❌ Xóa | ❌ Bảng upload sessions bị xóa |
| `upload_verified` | ❌ Xóa | ❌ Bảng upload sessions bị xóa |
| `l1_work_id` | `l1_work_item_id` | ⚠️ Đổi tên cột để khớp với `l1_work_items` |
| `source` | `source` | ✅ Không thay đổi nhưng có thêm giá trị `sync_run` |
| `created_at` | `created_at` | ✅ Không thay đổi |
| `updated_at` | `updated_at` | ✅ Không thay đổi |
| ❌ THÊM | `system_id` | ➕ FK tới systems |
| ❌ THÊM | `component_id` | ➕ FK tới system_components (optional) |
| ❌ THÊM | `collected_by_user_id` | ➕ FK tới users |
| ❌ THÊM | `sync_run_id` | ➕ FK tới sync_runs (optional) |

#### Bảng `evidence_excerpts` (cũ → mới)

| Cột Cũ | Cột Mới | Thay Đổi |
|--------|--------|---------|
| `id` | `id` | ✅ Không thay đổi |
| `investigation_id` | ❌ Xóa | ❌ Không còn liên kết với investigations |
| `evidence_id` | `evidence_id` | ✅ Giữ nguyên nhưng thay đổi FK |
| `excerpt_text` | ❌ Xóa | ❌ Chỉ giữ dữ liệu tham chiếu (line/timestamp) |
| `excerpt_type` | ❌ Xóa | ❌ Chỉ giữ dữ liệu tham chiếu |
| `line_start` | `from_line` | ⚠️ Đổi tên cột |
| `line_end` | `to_line` | ⚠️ Đổi tên cột |
| ❌ THÊM | `task_id` | ➕ Thêm FK tới tasks (composite key) |
| ❌ THÊM | `is_automatic` | ➕ Cho biết excerpt tự động tạo hay manual |
| ❌ THÊM | `from_at` | ➕ Thời gian bắt đầu (timestamp) |
| ❌ THÊM | `to_at` | ➕ Thời gian kết thúc (timestamp) |

#### Bảng `l1_work_items` (cũ: `l1_works`)

| Cột Cũ | Cột Mới | Thay Đổi |
|--------|--------|---------|
| `id` | `id` | ✅ Không thay đổi |
| `task_id` | `task_id` | ✅ Không thay đổi |
| `created_by_id` | `created_by_user_id` | ⚠️ Đổi tên cột |
| `title` | `title` | ✅ Không thay đổi |
| `request_content` | ❌ Xóa | ❌ Thay bằng các cột chi tiết |
| `status` | `status` | ✅ Không thay đổi |
| `originating_context` | ❌ Xóa | ❌ Không có trong schema mới |
| `generated_by_ai` | ❌ Xóa | ❌ Không có trong schema mới |
| `ai_draft_id` | ❌ Xóa | ❌ Không có trong schema mới |
| `created_at` | `created_at` | ✅ Không thay đổi |
| `updated_at` | `updated_at` | ✅ Không thay đổi |

---

## RÚT GỌN: CÁC THAY ĐỔI CHÍ YẾU TRONG PYTHON CODE

### 1. Models.py

```python
# CỦA TẠO
class Customer(db.Model):
    __tablename__ = 'customers'
    # ...

class Assessment(db.Model):
    __tablename__ = 'assessments'
    # ...

class EventChain(db.Model):
    __tablename__ = 'event_chains'
    # ...

class ObservedEvent(db.Model):
    __tablename__ = 'observed_events'
    # ...

class SystemComponent(db.Model):
    __tablename__ = 'system_components'
    # ...

class SystemTechnology(db.Model):
    __tablename__ = 'system_technologies'
    # ...

class Technology(db.Model):
    __tablename__ = 'technologies'
    # ...

class TaskType(db.Model):
    __tablename__ = 'task_types'
    # ...

class TaskEvidence(db.Model):
    __tablename__ = 'task_evidence'
    # ... many-to-many

class SourceSystemIdentifier(db.Model):
    __tablename__ = 'source_system_identifiers'
    # ...

class Integration(db.Model):
    __tablename__ = 'integrations'
    # ...

class SyncRun(db.Model):
    __tablename__ = 'sync_runs'
    # ...

class SyncError(db.Model):
    __tablename__ = 'sync_errors'
    # ...

# TẠI SỬA (đổi tên/cột)
class Evidence(db.Model):
    __tablename__ = 'evidence'  # CŨ: 'evidences'
    # XÓA: task_id, upload_id, upload_verified, evidence_type (thay bằng evidence_type_id)
    # THÊM: system_id, component_id, collected_by_user_id, sync_run_id
    # CẬP NHẬT: sha256_hash → sha256_checksum, l1_work_id → l1_work_item_id

class EvidenceExcerpt(db.Model):
    __tablename__ = 'evidence_excerpts'
    # XÓA: investigation_id, excerpt_text, excerpt_type
    # THÊM: task_id, is_automatic, from_at, to_at
    # CẬP NHẬT: line_start → from_line, line_end → to_line

class L1WorkItem(db.Model):
    __tablename__ = 'l1_work_items'  # CŨ: 'l1_works'
    # CẬP NHẬT: created_by_id → created_by_user_id
    # XÓA: request_content, originating_context, generated_by_ai, ai_draft_id

# XÓA
class Investigation(db.Model):  # ❌ HOÀN TOÀN XÓA
class EvidenceUploadSession(db.Model):  # ❌ HOÀN TOÀN XÓA
class IdempotencyKey(db.Model):  # ❌ HOÀN TOÀN XÓA
class Knowledge(db.Model):  # ❌ ĐỔI TÊN THÀNH SystemKnowledge

class SystemKnowledge(db.Model):  # CŨ: 'knowledge'
    __tablename__ = 'system_knowledge'
    # ...
```

### 2. Routes & Schemas

#### routes_evidence.py

```python
# THAY ĐỔI
from models import db, Task, Evidence, System, User  # Thêm TaskEvidence
# FROM: query Evidence.query.filter_by(task_id=task_id)
# TO: query TaskEvidence.query.filter_by(task_id=task_id).join(Evidence)

# THAY ĐỔI CỘT
# evidence.file_name → evidence.display_name
# evidence.sha256_hash → evidence.sha256_checksum
# evidence.l1_work_id → evidence.l1_work_item_id
```

#### routes_tasks.py

```python
# THAY ĐỔI
from models import db, Task, TaskType, TaskEvidence, Evidence
# TẠO LIÊN KẾT QUA TaskEvidence THAY VÌ TRỰC TIẾP
```

#### schemas.py

```python
# CẬP NHẬT SCHEMA
# evidenceType → evidenceTypeId (FK)
# fileName → displayName
# sha256Hash → sha256Checksum
# l1WorkId → l1WorkItemId
```

---

## TÓMT TẮT CÁC BƯỚC SỬA

1. **Tạo tất cả models mới** (Customer, Assessment, EventChain, v.v.) trong models.py
2. **Cập nhật models cũ**:
   - Đổi `evidences` → `evidence`, cập nhật các cột
   - Đổi `l1_works` → `l1_work_items`, cập nhật các cột
   - Xóa `Investigation`, `EvidenceUploadSession`
   - Đổi `Knowledge` → `SystemKnowledge`
3. **Tạo TaskEvidence model** (many-to-many giữa tasks ↔ evidence)
4. **Cập nhật routes_evidence.py**: Thay đổi truy vấn để sử dụng `TaskEvidence`
5. **Cập nhật routes_tasks.py**: Thay đổi liên kết task.evidences
6. **Cập nhật schemas.py**: Đổi tên các cột và FK
7. **Cập nhật auth.py**: Nếu có check permissions liên quan đến models bị xóa

---

## LƯU Ý QUAN TRỌNG

1. **Foreign Key Thay Đổi**: 
   - `evidence.evidence_type` từ VARCHAR → FK `evidence_type_id` tới bảng `evidence_types`
   - `evidence.l1_work_id` → `evidence.l1_work_item_id`

2. **Many-to-Many Mới**:
   - `task_evidence` liên kết `tasks.id` ↔ `evidence.id`
   - Thay vì task.evidences trực tiếp

3. **Bảng Bị Xóa**:
   - `Investigation` → Thay bằng `EventChain`, `ObservedEvent`, `AssessmentEvent`
   - `EvidenceUploadSession` → Không còn cần (cơ chế upload khác)
   - `Knowledge` → Rename thành `SystemKnowledge`

4. **Phụ Thuộc FK Mới**:
   - `evidence` giờ có FK tới `evidence_types`, `system_components`, `users`, `sync_runs`

---

## PRIORITY FIX

1. ⚠️ **Priority 1**: Tạo Customer, TaskType, Technology, TaskEvidence models
2. ⚠️ **Priority 2**: Sửa Evidence model (đổi tên bảng, cột, FK)
3. ⚠️ **Priority 3**: Sửa L1WorkItem model
4. ⚠️ **Priority 4**: Sửa routes_evidence.py (sử dụng TaskEvidence)
5. ⚠️ **Priority 5**: Xóa/Migrate Investigation → EventChain models
6. ⚠️ **Priority 6**: Cập nhật tất cả schemas, routes khác
