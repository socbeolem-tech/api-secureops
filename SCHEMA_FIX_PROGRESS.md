# Tóm tắt các sửa chữa đã thực hiện và cần thực hiện

## ✅ HOÀN THÀNH

### models.py
- [x] Đổi tên bảng `evidences` → `evidence`
- [x] Cập nhật cột Evidence: `file_name` → `display_name`, `sha256_hash` → `sha256_checksum`, `l1_work_id` → `l1_work_item_id`
- [x] Thêm FK mới cho Evidence: `system_id`, `evidence_type_id`, `component_id`, `collected_by_user_id`, `sync_run_id`
- [x] Xóa cột: `task_id`, `upload_id`, `upload_verified` (now many-to-many via task_evidence)
- [x] Cập nhật EvidenceExcerpt: Xóa `investigation_id`, thêm `task_id`, `is_automatic`, `from_at`, `to_at`, đổi tên `line_start` → `from_line`, `line_end` → `to_line`
- [x] Đổi tên `l1_works` → `l1_work_items`, cột `created_by_id` → `created_by_user_id`
- [x] Đổi tên `knowledge` → `system_knowledge`
- [x] Cập nhật FK trong KnowledgeSource: `knowledge.id` → `system_knowledge.id`
- [x] Xóa class: Investigation, EvidenceUploadSession, IdempotencyKey (keep but separate)
- [x] Thêm 23 bảng mới: Customer, TaskType, Technology, EvidenceType, TaskEvidence, SystemComponent, SystemTechnology, Assessment, SourceSystemIdentifier, Integration, SyncRun, SyncError, ObservedEvent, EventChain, EventChainDetail, AssessmentEvent, ComponentDependency, InvestigationCheck, và các bảng khác

### routes_evidence.py
- [x] Đổi route từ `/evidences` → `/evidence` (singular)
- [x] Cập nhật truy vấn để dùng TaskEvidence many-to-many thay vì direct task_id
- [x] Cập nhật tên cột: `file_name` → `display_name`, `sha256_hash` → `sha256_checksum`, `evidence_type` → `evidence_type_id`
- [x] Cập nhật upload endpoint để tạo both Evidence và TaskEvidence record
- [x] Thêm FK `system_id` và `collected_by_user_id` khi tạo evidence

## ⚠️ CẦN THỰC HIỆN

### routes_tasks.py
- [ ] Cập nhật import: Thêm TaskType, TaskEvidence, Customer
- [ ] Cập nhật relationships: Thay `task.evidences` bằng join through TaskEvidence
- [ ] Cập nhật FK refs: `task_type_id` (thêm), `system_id` giữ nguyên
- [ ] Cập nhật filter logic nếu có truy vấn trực tiếp evidence

### schemas.py
- [ ] Cập nhật Evidence schema: `fileName` → `displayName`, `sha256Hash` → `sha256Checksum`, `evidenceType` → `evidenceTypeId`
- [ ] Cập nhật EvidenceExcerpt schema: Thêm `taskId`, `isAutomatic`, `fromAt`, `toAt`, xóa `investigationId`
- [ ] Cập nhật L1WorkItem schema: Xóa `requestContent`, `originatingContext`, `generatedByAi`, `aiDraftId`
- [ ] Thêm schemas cho Task, TaskType, Technology, EvidenceType, Assessment, EventChain, v.v.

### app.py
- [ ] Cập nhật import models: Thêm tất cả models mới
- [ ] Cập nhật blueprint registration nếu có routes mới

### auth.py
- [ ] Nếu có check liên quan đến Investigation hoặc EvidenceUploadSession, cập nhật

### config.py & db_init.py
- [ ] Nếu có, cập nhật schema initialization

### test files
- [ ] test_phase2.py: Cập nhật các test liên quan đến Evidence, L1WorkItem
- [ ] test_api.sh / test_api.ps1: Cập nhật endpoint URLs từ `/evidences` → `/evidence`

### migrations/
- [ ] Tạo migration script để:
  - Rename bảng: evidences → evidence, l1_works → l1_work_items, knowledge → system_knowledge
  - Rename cột: file_name → display_name, sha256_hash → sha256_checksum, v.v.
  - Thêm cột mới vào evidence: system_id, evidence_type_id, component_id, collected_by_user_id, sync_run_id
  - Tạo task_evidence table (many-to-many)
  - Xóa cột task_id, upload_id, upload_verified từ evidence
  - Tạo tất cả bảng mới (40 bảng)

## DANH SÁCH BẢNG CẦN TẠO TRONG MIGRATIONS

1. customers
2. task_types
3. technologies
4. evidence_types
5. task_evidence (many-to-many)
6. system_components
7. system_technologies (many-to-many)
8. assessments
9. source_system_identifiers
10. integrations
11. sync_runs
12. sync_errors
13. observed_events
14. event_chains
15. event_chain_details (many-to-many)
16. assessment_events (many-to-many)
17. component_dependencies (many-to-many)
18. investigation_checks
19. collaborator_skills (if needed)
20. collaborator_availability (if needed)
21. duty_schedules (if needed)
22. shift_assignments (if needed)
23. shift_change_requests (if needed)
24. shift_configurations (if needed)
25. email_configurations (if needed)
26. email_templates (if needed)

## PRIORITY FIXES

| Priority | Phần Cần Sửa | Trạng thái |
|----------|--------------|-----------|
| 1 | routes_tasks.py | ⏳ Chờ |
| 2 | schemas.py | ⏳ Chờ |
| 3 | routes_evidence.py phần còn lại | ✅ Done |
| 4 | app.py imports | ⏳ Chờ |
| 5 | test files | ⏳ Chờ |
| 6 | migrations | ⏳ Chờ |

## LƯỚI ĐÃ CẬP NHẬT

```
OLD SCHEMA → NEW SCHEMA
=======================

evidences → evidence
├─ file_name → display_name
├─ sha256_hash → sha256_checksum
├─ l1_work_id → l1_work_item_id
├─ evidence_type (VARCHAR) → evidence_type_id (FK)
├─ [DELETE] task_id (now many-to-many via task_evidence)
├─ [DELETE] upload_id, upload_verified
├─ [ADD] system_id (FK)
├─ [ADD] component_id (FK, optional)
├─ [ADD] collected_by_user_id (FK)
└─ [ADD] sync_run_id (FK, optional)

evidence_excerpts
├─ [DELETE] investigation_id
├─ [ADD] task_id
├─ [ADD] is_automatic
├─ [ADD] from_at, to_at (timestamp)
├─ line_start → from_line
└─ line_end → to_line

l1_works → l1_work_items
├─ created_by_id → created_by_user_id
├─ [DELETE] request_content
├─ [DELETE] originating_context
├─ [DELETE] generated_by_ai
└─ [DELETE] ai_draft_id

knowledge → system_knowledge

investigations → [DELETED]
(replaced by: event_chains, observed_events, assessment_events)

task_evidence → [NEW]
├─ task_id (FK, PK)
└─ evidence_id (FK, PK)
```

## TIẾP THEO

Bạn muốn tôi:
1. Sửa routes_tasks.py tiếp theo?
2. Cập nhật schemas.py?
3. Tạo migration script?
4. Cả ba?
