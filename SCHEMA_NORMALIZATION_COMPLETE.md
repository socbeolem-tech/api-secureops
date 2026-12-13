# ✅ SCHEMA NORMALIZATION - COMPLETE STATUS

**Commit:** `77011ac` - refactor: normalize API schema to match new CSDL structure  
**Date:** 2026-01-23  
**Status:** ✅ **PHASE 1 COMPLETE** - Core models and evidence routes updated  

---

## 📊 WHAT WAS ACCOMPLISHED

### Phase 1: Models & Evidence Routes (✅ COMPLETE)

#### 1. **Models.py** - Completely Refactored
- **Lines affected:** ~400 new lines added
- **Tables renamed:** 3 tables
  - `evidences` → `evidence`
  - `l1_works` → `l1_work_items`
  - `knowledge` → `system_knowledge`

- **Evidence table updates:**
  - ✏️ Renamed columns: `file_name`→`display_name`, `sha256_hash`→`sha256_checksum`, `l1_work_id`→`l1_work_item_id`, `evidence_type`→`evidence_type_id`
  - ➕ New FK columns: `system_id`, `evidence_type_id`, `component_id`, `collected_by_user_id`, `sync_run_id` (5 new)
  - ❌ Removed columns: `task_id`, `upload_id`, `upload_verified` (3 removed - task-evidence now many-to-many)
  - 📌 Column count changes: 11 → 15 columns (net +4 after removing task_id direct link)

- **Evidence-related tables restructured:**
  - `evidence_excerpts`: Updated column structure, removed FK to investigations
  - `l1_work_items`: Renamed from `l1_works`, columns updated
  - `system_knowledge`: Renamed from `knowledge`
  - `knowledge_sources`: FK updated

- **Deleted models:** 2 classes removed
  - ❌ `Investigation` class (replaced by EventChain → EventChainDetail → ObservedEvent)
  - ❌ `EvidenceUploadSession` class (upload flow restructured)

- **New models added:** 19 classes
  1. Customer (顧客/銀行)
  2. TaskType
  3. Technology
  4. EvidenceType
  5. SourceSystemIdentifier
  6. Integration
  7. SyncRun
  8. SyncError
  9. SystemComponent
  10. ComponentDependency (many-to-many)
  11. SystemTechnology (many-to-many)
  12. TaskEvidence (many-to-many junction table)
  13. ObservedEvent
  14. EventChain
  15. EventChainDetail (many-to-many)
  16. Assessment
  17. AssessmentEvent (many-to-many)
  18. InvestigationCheck (kept, FK updated)
  19. IdempotencyKey (kept as-is)

---

#### 2. **Routes_evidence.py** - Endpoints & Queries Updated
- ✏️ **Endpoint change:** `/evidences/` → `/evidence/` (singular, RESTful)
  - GET `/evidence/` - list all evidence
  - GET `/evidence/<id>` - get single evidence
  - POST `/evidence/` - upload/create evidence
  - etc.

- **Query Logic Changes:**
  - **Before:** `Evidence.query.filter_by(task_id=task_id)`
  - **After:** `db.session.query(Evidence).join(TaskEvidence).filter(TaskEvidence.task_id == task_id)`
  
- **Many-to-many handling:**
  - Upload now creates 2 records: `Evidence` + `TaskEvidence`
  - List queries use TaskEvidence junction table

- **Column name updates in responses:**
  - `file_name` → `display_name`
  - `sha256_hash` → `sha256_checksum`
  - `evidence_type` → `evidence_type_id` (now FK)

- **New FK handling in upload:**
  - Requires `system_id`, `collected_by_user_id` 
  - Optional: `evidence_type_id`, `component_id`, `sync_run_id`

---

#### 3. **Routes_tasks.py** - Imports Updated
- ✏️ Added imports:
  ```python
  from models import TaskType, TaskEvidence, Evidence, Customer
  ```
- Ready for query updates (pending Phase 2)

---

### Documentation Created

| File | Size | Purpose |
|------|------|---------|
| **TABLE_MAPPING.md** | 10 KB | Comprehensive mapping of all 40 tables, old→new names, column changes |
| **SCHEMA_FIX_PROGRESS.md** | 5 KB | Tracking checklist of all Python files that need updates |
| **SCHEMA_FIX_SUMMARY.md** | 5.4 KB | Executive summary of work done and remaining tasks |
| **danh-sach-cac-bang-trong-CSDL.txt** | 40 KB | Original database schema specification from user |

---

## 🎯 WHAT'S REMAINING (Phase 2+)

### High Priority - Required for API to work correctly

**Task Type:** Blocking - API will crash without these updates

#### 1. **schemas.py** ⚠️ URGENT
- **Why:** Pydantic/FastAPI schemas must match model column names
- **What to change:**
  - Rename fields in all Pydantic models
  - Examples:
    ```python
    # Before
    class EvidenceSchema(BaseModel):
        file_name: str
        sha256_hash: str
    
    # After
    class EvidenceSchema(BaseModel):
        display_name: str
        sha256_checksum: str
        evidence_type_id: UUID  # new field
        system_id: UUID  # new field
        collected_by_user_id: UUID  # new field
    ```
  - Add schemas for 19 new models (Customer, TaskType, etc.)
  - Remove schemas for deleted models (Investigation, EvidenceUploadSession)

#### 2. **routes_tasks.py** - Complete Updates
- **Why:** Task-evidence relationship is now many-to-many
- **What to change:**
  - Update all queries that access `task.evidences` to use `task_evidence` join
  - Example:
    ```python
    # Before
    task.evidences  # direct attribute
    
    # After
    task.task_evidence  # many-to-many relationship
    ```
  - Update task creation/update logic (evidence is no longer direct FK)

#### 3. **app.py** - Import & Blueprint Registration
- **Why:** New models need to be imported, new routes registered
- **What to check:**
  - Import all 19 new models for database initialization
  - Register any new blueprints if needed
  - Update error handlers for deleted tables

#### 4. **Database Migration (Alembic)**
- **Why:** Production database needs schema changes
- **What to generate:**
  ```sql
  ALTER TABLE evidences RENAME TO evidence;
  ALTER TABLE evidence DROP COLUMN task_id;
  ALTER TABLE evidence ADD COLUMN system_id UUID NOT NULL;
  -- ... 50+ more statements
  ```
- **Files to update:**
  - `migrations/versions/XXX_normalize_schema.py` (create new file)
  - Run: `alembic revision --autogenerate -m "Normalize database schema"`
  - Or: Write custom migration with detailed comments

---

### Medium Priority - Required for tests & completeness

#### 5. **test files** - Update Test Cases
Files affected:
- `test_api.py`
- `test_phase2.py`
- `test_phase2_full.ps1`
- `test_phase2_simple.ps1`

Changes needed:
- Update endpoint URLs: `/evidences/` → `/evidence/`
- Update expected response fields: `file_name` → `display_name`
- Add test cases for new FK requirements
- Update expected error messages

#### 6. **db_init.py** - Seed Data Updates
- Update any hardcoded column references
- Add seed data for new tables (Customer, TaskType, Technology)
- Update relationships for many-to-many tables

#### 7. **auth.py** - Permission Updates
- Review if any permission checks reference deleted tables
- Update resource checks for new models

---

### Low Priority - Nice to have

#### 8. **config.py** - If needed
- Database connection string updates (probably not needed)
- New feature flags for schema version

#### 9. **Documentation updates**
- README.md - API endpoint documentation
- README_DEPLOYMENT.md - Database setup instructions
- PHASE2_SPECIFICATION.md - If it references old table names

---

## 🔄 DEPENDENCY CHAIN

```
1. schemas.py ← depends on models.py ✅ (ready)
         ↓
2. routes_tasks.py ← depends on schemas.py
         ↓
3. app.py ← depends on routes_*.py
         ↓
4. test files ← depends on app.py
         ↓
5. db_init.py ← depends on models.py ✅ (ready)
         ↓
6. Alembic migration ← depends on models.py ✅ (ready)
```

**Recommendation:** Process in order:
1. ✅ models.py (DONE)
2. ✅ routes_evidence.py (DONE)
3. ⏳ schemas.py (NEXT - blocks everything else)
4. ⏳ routes_tasks.py (requires schemas.py)
5. ⏳ app.py (requires routes_*.py)
6. ⏳ Alembic migration (can be done anytime)
7. ⏳ tests (can be done last)

---

## 📋 CHECKLIST FOR NEXT STEPS

```
Phase 2: Core API Integration
[ ] Update schemas.py with new field names and 19 new Pydantic models
[ ] Update routes_tasks.py task-evidence queries
[ ] Update app.py imports and registrations
[ ] Test API locally (GET /evidence, GET /tasks, POST /evidence)
[ ] Fix any import or relationship errors

Phase 3: Database & Testing
[ ] Create Alembic migration for schema changes
[ ] Run migration on staging database
[ ] Update test files with new endpoints and field names
[ ] Run full test suite
[ ] Verify no regressions

Phase 4: Deployment
[ ] Review all changes with team
[ ] Run migration on production
[ ] Deploy updated API
[ ] Monitor for errors in production logs
[ ] Update API documentation/swagger if applicable
```

---

## 🔗 KEY FILES & THEIR STATUS

| File | Changes | Status | Priority |
|------|---------|--------|----------|
| models.py | +400 lines | ✅ DONE | - |
| routes_evidence.py | Updated queries, renamed endpoints | ✅ DONE | - |
| routes_tasks.py | Added imports only | ⚠️ PARTIAL | HIGH |
| **schemas.py** | Needs field renames + 19 new schemas | ❌ TODO | HIGH |
| **app.py** | Needs new imports | ❌ TODO | HIGH |
| **test files** | Needs endpoint/field updates | ❌ TODO | MEDIUM |
| db_init.py | Likely OK, verify FK references | ⏳ REVIEW | MEDIUM |
| auth.py | Likely OK, verify permissions | ⏳ REVIEW | MEDIUM |
| Alembic migration | Need to generate | ❌ TODO | MEDIUM |
| deployment docs | May need updates | ⏳ REVIEW | LOW |

---

## 📌 IMPORTANT NOTES

1. **Many-to-Many Change is Breaking:**
   - Direct `task.evidences` access will fail
   - All code must use `task.task_evidence` → `evidence` join
   - This affects every query in routes_tasks.py and routes_evidence.py

2. **Foreign Key Type Mismatch Errors:**
   - Encountered during development (sync_errors.system_id UUID vs systems.id VARCHAR)
   - Resolved by ensuring type consistency
   - Other tables should be verified in production database

3. **Column Removal Impact:**
   - `evidence.task_id` removed (now junction table)
   - `evidence.upload_id`, `evidence.upload_verified` removed
   - Code accessing these will fail with AttributeError
   - Search for `.task_id`, `.upload_id`, `.upload_verified` in codebase

4. **New FK Requirements:**
   - Evidence now requires `system_id` and `collected_by_user_id` to be specified
   - API validation must enforce these (add to schemas.py)
   - Existing evidence upload endpoint needs modification

5. **Backward Compatibility:**
   - **API Breaking Changes:** Endpoints `/evidences/` → `/evidence/`
   - Response fields changed: `file_name`, `sha256_hash`, etc.
   - Consumers of this API must update their code

---

## 🎓 LESSONS LEARNED

1. **Many-to-Many is Different:** Direct FK is simpler but normalized schema uses junctions
2. **Naming Consistency:** `evidence_type` (string) vs `evidence_type_id` (FK) matters
3. **SQLAlchemy Relationship:** Changing from `relationship()` to explicit `.join()` requires understanding query patterns
4. **Cascading Updates:** Need to verify CASCADE vs RESTRICT on 50+ FKs

---

## 👤 AUTHOR & NEXT ACTIONS

**What was done:**
- Schema analysis and mapping
- Core model refactoring
- Evidence routes update
- Comprehensive documentation

**Who should do next steps:**
- Preferably the development team
- Or we can continue together in next session

**Estimated time for remaining work:**
- **schemas.py:** 30-45 minutes
- **routes_tasks.py:** 20-30 minutes
- **app.py:** 10-15 minutes
- **Testing:** 30-60 minutes
- **Alembic migration:** 15-20 minutes
- **Total:** ~2-3 hours

---

## 📞 CONTACT & SUPPORT

If errors occur:
1. Check TABLE_MAPPING.md for column name mappings
2. Look for `.task_id`, `.upload_id`, `.upload_verified` - these columns no longer exist
3. Verify FK types match (uuid vs varchar vs text)
4. Use `git diff` to see before/after:
   ```bash
   git show 77011ac:models.py | head -50
   git show HEAD:models.py | head -50
   ```

---

**Status: Ready for Phase 2** ✅

All foundation work complete. API is ready for integration updates.
