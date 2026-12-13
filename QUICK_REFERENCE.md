# 🎯 SCHEMA NORMALIZATION - QUICK REFERENCE

## ✅ PHASE 1 COMPLETE: Models & Evidence Routes

### What Changed

**3 Tables Renamed:**
```
evidences              →  evidence              ✏️
l1_works               →  l1_work_items         ✏️
knowledge              →  system_knowledge      ✏️
```

**Evidence Table (11 → 15 columns):**
```
✏️ Renamed:
  file_name            →  display_name
  sha256_hash          →  sha256_checksum
  l1_work_id           →  l1_work_item_id
  evidence_type        →  evidence_type_id (FK)

➕ Added (5 new FKs):
  system_id            (UUID, NOT NULL)
  evidence_type_id     (UUID, FK)
  component_id         (UUID, nullable)
  collected_by_user_id (UUID, NOT NULL)
  sync_run_id          (UUID, nullable)

❌ Removed (3):
  task_id              (now many-to-many via task_evidence)
  upload_id
  upload_verified
```

**Task ↔ Evidence Relationship:**
```
Before (Direct FK):        After (Many-to-Many):
  Task.evidences ───→ Evidence    Task ──→ TaskEvidence ──→ Evidence
  (1-N direct)                    (1-N junction table)
```

**19 New Models Added:**
1. Customer
2. TaskType
3. Technology
4. EvidenceType
5. SourceSystemIdentifier
6. Integration
7. SyncRun
8. SyncError
9. SystemComponent
10. ComponentDependency
11. SystemTechnology
12. TaskEvidence (junction)
13. ObservedEvent
14. EventChain
15. EventChainDetail
16. Assessment
17. AssessmentEvent
18. InvestigationCheck
19. IdempotencyKey

**2 Models Deleted:**
- ❌ Investigation (replaced by EventChain → EventChainDetail)
- ❌ EvidenceUploadSession (upload flow restructured)

---

## 📡 Routes Updated

**Endpoints Changed:**
```
/evidences/          →  /evidence/           (singular)
/evidences/<id>      →  /evidence/<id>
```

**Query Pattern:**
```python
# Before:
task.evidences

# After:
db.session.query(Evidence)
  .join(TaskEvidence)
  .filter(TaskEvidence.task_id == task_id)
```

---

## 📊 Files Modified (Git Commit 77011ac)

| File | Changes | Lines |
|------|---------|-------|
| **models.py** | +19 models, rename 3, delete 2, update 10 columns | +400 |
| **routes_evidence.py** | Endpoints, queries, FK handling | ~150 |
| **routes_tasks.py** | Imports added | +3 |
| **TABLE_MAPPING.md** | Old→New mapping (NEW) | 10 KB |
| **SCHEMA_FIX_PROGRESS.md** | Progress tracking (NEW) | 5 KB |
| **SCHEMA_FIX_SUMMARY.md** | Work summary (NEW) | 5 KB |

**Total: 6 files, ~600 lines added/changed**

---

## ⏳ PHASE 2 TODO (Blocking Issues)

| Priority | File | Work | Est. Time | Status |
|----------|------|------|-----------|--------|
| 🔴 HIGH | schemas.py | Rename 50+ fields, add 19 schemas, remove 2 | 30-45 min | ❌ TODO |
| 🔴 HIGH | routes_tasks.py | Update task-evidence queries | 20-30 min | ⚠️ PARTIAL |
| 🔴 HIGH | app.py | Register new models & imports | 10-15 min | ❌ TODO |
| 🟡 MED | tests/* | Update endpoints & fields | 30-60 min | ❌ TODO |
| 🟡 MED | Alembic migration | Generate schema changes | 15-20 min | ❌ TODO |
| 🟢 LOW | db_init.py | Verify FK references | 10-15 min | ⏳ REVIEW |
| 🟢 LOW | docs | Update README, deployment guides | 20-30 min | ⏳ REVIEW |

**Total Remaining: ~2-3 hours**

---

## 🚀 HOW TO PROCEED

**Next: Update schemas.py** (highest impact, blocks everything)

```python
# Example changes needed:
class EvidenceSchema(BaseModel):
    # Old field names → Remove from schema
    file_name: str              # ❌ Delete
    sha256_hash: str            # ❌ Delete
    
    # New field names → Add to schema
    display_name: str           # ✅ Add
    sha256_checksum: str        # ✅ Add
    evidence_type_id: UUID      # ✅ New FK
    system_id: UUID             # ✅ New FK
    collected_by_user_id: UUID  # ✅ New FK
    component_id: Optional[UUID] # ✅ Optional FK
    sync_run_id: Optional[UUID]  # ✅ Optional FK
    l1_work_item_id: UUID       # ✅ Renamed FK
```

---

## ⚠️ CRITICAL BREAKING CHANGES

1. **Endpoint URLs changed:** Any client using `/evidences/` must switch to `/evidence/`
2. **Response fields renamed:** Clients must expect `display_name` not `file_name`
3. **Task-evidence no longer direct:** Code accessing `task.evidences` will crash
4. **New FK requirements:** Evidence upload now requires `system_id`, `collected_by_user_id`
5. **Column removal:** Old code checking `.task_id`, `.upload_id` will fail

---

## 🔗 DOCUMENTATION

- 📄 [SCHEMA_NORMALIZATION_COMPLETE.md](SCHEMA_NORMALIZATION_COMPLETE.md) - Full status & checklist
- 📄 [TABLE_MAPPING.md](TABLE_MAPPING.md) - Detailed column-by-column mapping
- 📄 [SCHEMA_FIX_PROGRESS.md](SCHEMA_FIX_PROGRESS.md) - File-by-file progress tracking
- 📄 [danh-sach-cac-bang-trong-CSDL.txt](danh-sach-cac-bang-trong-CSDL.txt) - Original DB schema

---

## 🧪 TESTING STRATEGY

After Phase 2 updates, test in this order:

```
1. ✅ models.py imports
   python -c "from models import Evidence, TaskEvidence, Customer; print('OK')"

2. ✅ schemas.py imports
   python -c "from schemas import EvidenceSchema; print('OK')"

3. ✅ routes imports
   python -c "from routes_evidence import *; print('OK')"

4. ✅ app starts
   python app.py  # Should not error on startup

5. ✅ API test
   curl http://localhost:5000/evidence/

6. ✅ Full test suite
   pytest test_phase2.py -v
```

---

## 💾 GITHUB STATUS

- **Branch:** main
- **Commits:** 2 new commits (77011ac, a431e56)
- **Status:** Pushed ✅
- **Latest message:** "docs: add comprehensive schema normalization completion status"

```
77011ac - refactor: normalize API schema to match new CSDL structure
a431e56 - docs: add comprehensive schema normalization completion status
```

---

**Made with ❤️ by Copilot**  
**Last updated:** 2026-01-23  
**Progress:** Phase 1/3 Complete (33%)
