# Imports Application

**Version:** 1.9  
**Status:** Architecture approved for MVP  
**Application:** `imports`

---

## 1. Purpose

The `imports` application manages the intake, validation, storage, processing orchestration, and lifecycle of uploaded log files.

Its responsibilities include:

- accepting uploaded log files;
- validating file size, format, and content;
- detecting duplicate files;
- sanitizing uploaded files before permanent storage and preserving immutable sanitized files;
- managing storage zones and capacity;
- maintaining import history;
- scheduling file processing;
- managing file movement, retention, and cleanup;
- protecting evidence files;
- recording relevant operations in the Audit Log.

The application is designed for passive log collection and analysis. It does not modify monitored systems.

## 2. Application Boundaries

### 2.1 Responsibilities

The `imports` application owns:

- temporarily quarantined upload files until validation and sanitization are complete;
- permanently stored sanitized files;
- import records and processing-attempt history;
- file validation and duplicate detection;
- storage configuration and capacity rules;
- storage movement and retention;
- evidence protection lifecycle;
- processing queue orchestration;
- controlled access to sanitized evidence files.

### 2.2 External responsibilities

The following responsibilities belong to other components:

- `sources` manages DataSource, DataStream, their types, formats, statuses, and priorities.
- Data Storage manages cleaned and normalized log records.
- The processing component parses permanently stored sanitized files and produces normalized records.
- Alert and Incident Management handles detected security events and investigations.
- Audit Log stores the history of relevant user and system operations.
- Self-Diagnostics monitors important system conditions, including storage and encryption-key availability.

The `imports` application does not directly manage alerts, incidents, or normalized log records.

## 3. Data Model

The MVP uses three main models:

- `Import`
- `ImportAttempt`
- `StorageSettings`

### 3.1 Import

One `Import` represents one uploaded file.

An Import is linked to one `sources.DataStream` using a ForeignKey with `PROTECT`.

Suggested fields:

| Field | Description |
|---|---|
| `id` | Primary key |
| `stream` | Related DataStream |
| `file` | Permanently stored sanitized file; empty for rejected attempts |
| `original_filename` | Original filename |
| `original_size` | Original file size in bytes, when known |
| `stored_size` | Actual stored file size |
| `original_checksum` | SHA-256 checksum of the original file |
| `stored_checksum` | SHA-256 checksum of the permanently stored sanitized file |
| `status` | Import lifecycle status |
| `integrity_status` | Separate file integrity state |
| `storage_tier` | Current storage zone |
| `movement_status` | File movement state |
| `retention_until` | Automatic deletion deadline; nullable |
| `is_protected` | Evidence protection flag |
| `created_at` | Import creation time |
| `updated_at` | Last update time |
| `started_at` | Latest processing start time |
| `completed_at` | Latest successful processing completion time |
| `rejection_reason` | Reason for rejection |
| `failure_reason` | Processing or internal failure reason |

File sizes are stored in bytes. The interface displays them in MiB.

All timestamps use timezone-aware UTC.

### 3.2 Import statuses

The `Import.status` field represents the overall import and processing lifecycle.

| Status | Meaning |
|---|---|
| `REJECTED` | File upload was not accepted |
| `UPLOADED` | File was accepted and stored |
| `QUEUED` | File is waiting for processing |
| `PROCESSING` | File is currently being processed |
| `COMPLETED` | Processing completed successfully |
| `FAILED` | Processing or internal operation failed |

`Cancelled` is not an Import status. Cancellation applies to an individual `ImportAttempt`.

A queued processing attempt cancelled before execution receives `ImportAttempt.status = CANCELLED`. The Import returns to `UPLOADED` and can be queued again.

A rejected upload creates an Import record with a rejection reason. Its file field remains empty.

### 3.3 Integrity status

File integrity is tracked separately from processing status.

Suggested values:

- `OK`
- `PROBLEM`

If a checksum mismatch is detected:

- the integrity state becomes `PROBLEM`;
- processing is blocked;
- the reason is recorded;
- the operation is audited;
- an Administrator may initiate restoration from backup.

After restoration:

- the restored file's checksum is compared with the expected `stored_checksum`;
- the integrity state returns to `OK` only if the checksum matches;
- processing may resume only after integrity has been confirmed;
- if restoration fails or the checksum still differs, the file remains in `PROBLEM` and processing stays blocked.

The damaged copy must not be automatically deleted or overwritten. It remains isolated and unavailable for processing while its integrity state is `PROBLEM`. An unsuccessful restoration is recorded in the Audit Log.

If restoration cannot recover a valid copy, an Administrator may initiate manual cleanup of the damaged file only when the Administrator has the required special deletion permission and provides a reason. The operation must be recorded in the Audit Log. If the file is protected or associated with an active incident or investigation, deletion is prohibited until the relevant protection or investigation hold has been formally cleared. The damaged file must not be removed automatically by retention or capacity cleanup.

An integrity problem must not be treated as an ordinary processing failure.

### 3.4 Movement status

File movement is independent of processing status.

Suggested values:

- `IN_PLACE`
- `PENDING_MOVE`
- `MOVING`
- `MOVED`
- `MOVE_FAILED`

The `storage_tier` field identifies the current storage zone:

- `HOT`
- `ARCHIVE`
- `EVIDENCE_VAULT`

### 3.5 ImportAttempt

`ImportAttempt` stores the history of individual processing attempts.

Suggested fields:

| Field | Description |
|---|---|
| `id` | Primary key |
| `import` | Related Import |
| `attempt_number` | Continuous attempt number |
| `status` | Attempt status |
| `processor_version` | Version of the processing component |
| `started_at` | Start time |
| `completed_at` | Completion time |
| `error_reason` | Failure or cancellation reason |
| `initiated_by` | User who initiated a manual operation |

Attempt statuses:

- `QUEUED`
- `PROCESSING`
- `COMPLETED`
- `FAILED`
- `CANCELLED`

The processor version is assigned when processing begins.

Attempt numbers are continuous and are not reset.

### 3.6 StorageSettings

`StorageSettings` is a global singleton configuration model.

It contains storage limits, retention periods, queue settings, thresholds, and cleanup policies.

Multiple storage locations and devices are outside the MVP.

## 4. Sanitized Files and Processed Data

The system distinguishes between the temporarily uploaded file, the permanently stored sanitized file, and the processed records.

### 4.1 Temporary uploaded file

The original uploaded file is received into a temporary quarantine area.

It is used only for:
- initial validation;
- duplicate detection;
- confidential-data sanitization.

The original upload is not permanently retained.

After successful sanitization and permanent storage of the sanitized file, the temporary original must be deleted.

If validation or sanitization is rejected or fails, the temporary file must be deleted through the temporary-storage cleanup mechanism. Cleanup must also handle unexpected application termination.

### 4.2 Sanitized File

Only the sanitized version is permanently stored by `imports`.

Requirements:
- confidential values are removed before permanent storage;
- the sanitized file becomes immutable after acceptance;
- overwrite and append operations are not permitted;
- its SHA-256 checksum is retained and verified after storage, movement, and restoration;
- the sanitized file may be used for future reprocessing.

If the system cannot reliably sanitize a supported file format or encounters an unsupported or ambiguous structure, the upload is rejected. An unsanitized original must not be permanently stored.

The `original_checksum` may be calculated from the temporary upload for duplicate detection. It is retained as checksum metadata only; the original file content is not retained. The `stored_checksum` identifies the sanitized file.

### 4.3 Processed records

The processing component reads the permanently stored sanitized file and produces cleaned and normalized log records.

Processed records are stored separately in Data Storage and linked to the corresponding Import and ImportAttempt.

Processing never modifies the sanitized file.

### 4.4 Processing history

Each processing result is associated with:
- the Import;
- the corresponding ImportAttempt;
- the processor version.

Previous processing results are retained when a file is processed again.

A new processing operation creates a new result rather than overwriting the previous result.

## 5. Storage Architecture

The MVP uses three logical storage zones.

### 5.1 Initial capacity allocation

Total initial capacity: **1 GiB (1024 MiB)**.

| Zone | Initial allocation |
|---|---:|
| Hot Storage | 200 MiB |
| Archive Storage | 550 MiB |
| Evidence Vault | 174 MiB |
| Unallocated reserve | 100 MiB |
| **Total** | **1024 MiB** |

The unallocated reserve is not an active storage zone and is unavailable for file intake or allocation to any active zone by default.

Only an Administrator may redistribute some or all of the reserve to active storage zones. Such redistribution increases the selected zone quota and reduces the unallocated reserve by the same amount. The total configured capacity does not change.

Evidence Vault has its own quota and counts toward total physical storage capacity.

A separate logical zone does not require a separate physical disk in the MVP.

### 5.2 Hot Storage

Hot Storage contains recently uploaded files available for processing.

Default retention before archival: 7 days.

This period determines when a file becomes eligible for archival. It is not the final deletion deadline.

### 5.3 Archive Storage

Archive Storage contains files that have passed the Hot Storage period or belong to archived sources or streams.

Default retention: 90 days from the original import date.

### 5.4 Evidence Vault

Evidence Vault stores protected sanitized files.

Requirements:

- separate storage quota;
- only sanitized files are stored;
- sanitized files remain unchanged;
- protected files are not automatically deleted.

Encryption-key availability is an MVP operational requirement, but cryptographic implementation is specified separately from the file lifecycle. See Section 15.1. The Evidence Vault lifecycle does not prescribe encryption algorithms, key hierarchy, key storage technology, or key-rotation procedures.

## 6. Storage Capacity Management

### 6.1 Configurable limits

`StorageSettings` includes:

- `max_file_size`
- `total_storage_limit`
- `hot_storage_limit`
- `archive_storage_limit`
- `evidence_storage_limit`
- `hot_retention_days`
- `archive_retention_days`
- `evidence_retention_days`
- `archive_enabled`
- `warning_threshold`
- `critical_threshold`
- `default_overflow_action`
- `hot_normal_limit_percent`
- `hot_high_limit_percent`
- cleanup policy settings
- queue scan interval

The default overflow action is `STOP_INGESTION`.

The default maximum file size is 5 MiB (5,242,880 bytes).

It applies to the original uncompressed upload.

The maximum file size is configurable.

### 6.2 Capacity thresholds

Default storage warning thresholds:

- 80% — warning;
- 95% — critical.

Thresholds are configurable.

The system must not allow storage quotas to exceed total available capacity.

Administrators may redistribute quotas between storage zones within the configured total capacity.

A quota cannot be reduced below its current usage.

The configured `total_storage_limit` must not exceed the actual storage capacity allocated to LogSentry. Increasing this setting alone does not create physical capacity. For the MVP, physical storage expansion is performed at the deployment or infrastructure level; only after additional capacity is actually available may the configured total limit be increased.

Before redistributing any part of the Unallocated Reserve to an active zone, the system must verify that the resulting zone quotas remain within the configured total capacity and that the underlying storage backend has sufficient actual usable capacity for the resulting allocation. If the backend cannot support the requested allocation, the redistribution is rejected. Redistributing the reserve does not itself expand the backend or create free disk space.

### 6.3 Upload admission by priority

The effective priority is owned and calculated by the `sources` application. `imports` does not define or store source or stream priority; it reads the effective priority from the associated `DataStream`.

The effective priority is obtained from `DataStream`:

- explicitly configured stream priority takes precedence;
- otherwise, the stream inherits its parent DataSource priority.

Default Hot Storage admission rules:

| Hot Storage usage | Accepted priorities |
|---|---|
| Up to and including 50% | Normal, High, Critical |
| Above 50% and up to and including 75% | High, Critical |
| Above 75% | Critical only |

Thresholds are configurable.

The system checks admission conditions before upload and again immediately before final acceptance.

Reserved capacity for uploads not yet fully written must be taken into account.

If the priority is no longer permitted at final acceptance, the upload is rejected.

Already accepted files are not rolled back when thresholds subsequently change.

Critical priority cannot override physical storage limits.

### 6.4 Queue priority

Processing queue order:

1. Critical
2. High
3. Normal

FIFO order applies within the same priority.

The MVP uses one processing worker and processes one file at a time.

Lower-priority tasks may wait while higher-priority tasks are available.

## 7. Storage Overflow Handling

When storage capacity is insufficient:

- new uploads are rejected;
- the Import receives `REJECTED`;
- the rejection reason is recorded;
- the file is not permanently stored;
- the operation is recorded in Audit Log.

The default behavior is to stop ingestion until capacity becomes available.

Ingestion resumes automatically when sufficient capacity becomes available and admission rules are satisfied.

Protected evidence must never be automatically deleted to make room.

If protected evidence occupies all available capacity, the system stops ingestion and requires administrative action, such as capacity expansion, authorized evidence unprotection, or authorized removal.

A failed upload attempt must still be recordable without depending on the unavailable storage space.

## 8. File Validation and Upload Acceptance

### 8.1 Validation rules

The system validates:

- file size;
- file extension;
- MIME type;
- actual file content;
- compatibility with the expected DataStream format.

MIME type alone is insufficient.

The DataStream's configured `data_format` defines the expected format.

Only supported formats are accepted.

After format validation, the system sanitizes the temporary upload before permanent storage. Only the sanitized result may be accepted and stored. If reliable sanitization is not possible, the upload is rejected and the temporary original is deleted.

### 8.2 Empty files

Files with a size of zero bytes are rejected.

The rejection is recorded, but the file is not stored.

### 8.3 Oversized files

Files exceeding `max_file_size` are rejected before permanent storage.

The system records the known original size and rejection reason.

It does not need to read the entire file or calculate a checksum.

The web server and Django request layer must also enforce appropriate request-size limits.

### 8.4 Source and stream status

Upload is allowed only when both conditions are true:

- `DataSource.status = ACTIVE`
- `DataStream.status = ACTIVE`

A `DISABLED` DataSource blocks new uploads through all of its DataStreams, even when an individual DataStream remains `ACTIVE`. Disabling a DataSource does not change the statuses of its child DataStreams.

When the DataSource returns to `ACTIVE`, uploads may resume only through child DataStreams whose own status is `ACTIVE`. Child DataStreams with status `DISABLED` or `ARCHIVED` remain unavailable.

Archiving a DataSource archives all of its child DataStreams. An `ARCHIVED` DataSource or DataStream cannot receive new uploads and cannot be reactivated through the MVP lifecycle controls.

The upload decision follows the combined source/stream status matrix defined in `sources-application.md`. Imports must fail closed: any status combination other than `DataSource = ACTIVE` and `DataStream = ACTIVE` rejects the upload. Rejected attempts are recorded with the appropriate reason.

### 8.5 Final acceptance

The final acceptance operation must recheck:

- DataSource status;
- DataStream status;
- effective priority;
- storage capacity;
- applicable admission thresholds.

The final check and acceptance use a database transaction and row-level locking (`select_for_update()`) for the relevant source and stream records.

The system must also coordinate capacity reservation so concurrent uploads cannot exceed configured limits.

If the final conditions are not satisfied, the Import is rejected.

If all conditions are satisfied, the Import is accepted and its file is permanently stored.

## 9. Duplicate Detection

Duplicate detection uses SHA-256 calculated from the temporary original upload before sanitization.

Only the checksum metadata is retained; the original file content is not permanently stored.

The comparison is limited to files associated with the same DataStream.

Identical content in different DataStreams may be imported separately.

A new upload is blocked if an identical file in the same stream has one of these statuses:

- `UPLOADED`
- `QUEUED`
- `PROCESSING`
- `COMPLETED`

A previous `FAILED` or `REJECTED` Import does not prevent another upload.

A database-level conditional unique constraint on `(stream, original_checksum)` for active and accepted statuses protects against concurrent duplicate uploads.

A duplicate attempt is recorded in Audit Log. It does not create another accepted Import.

## 10. Processing Lifecycle

### 10.1 Automatic processing

After successful upload, the Import enters the processing queue automatically.

Processing follows effective source/stream priority.

One worker processes one file at a time in the MVP.

### 10.2 Processing failures

If processing fails:

- the Import receives `FAILED`;
- the attempt receives `FAILED`;
- the error reason is recorded;
- the sanitized file remains unchanged;
- the worker continues with the next queued file.

No automatic processing retry is performed in the MVP.

### 10.3 Manual retry

An Analyst or Administrator may manually retry a failed Import.

The ordinary failure-recovery limit is two attempts:

- first automatic attempt;
- one manual retry.

After two failed attempts, another recovery cycle requires explicit Administrator authorization.

The authorization and reason are recorded in Audit Log.

### 10.4 Reprocessing completed files

A successfully processed Import may be reprocessed after improvements to the processing component.

This operation:

- creates a new ImportAttempt;
- preserves previous results;
- associates the new result with the processor version;
- leaves the permanently stored sanitized file unchanged.

Reprocessing completed files is not limited by the ordinary failure-recovery limit.

### 10.5 Cancelling queued processing

An Administrator or Analyst may cancel a queued processing attempt.

The attempt receives `CANCELLED`.

The Import returns to `UPLOADED`.

Active processing is not forcibly interrupted.

Cancellation is recorded in the attempt history and Audit Log.

### 10.6 Processing notifications

The MVP does not send separate notifications about processing completion or failure.

The result and error history are available through Import and ImportAttempt records.

## 11. File Movement and Archiving

### 11.1 Movement triggers

Files may be moved when:

- the Hot Storage retention period expires;
- a DataSource or DataStream becomes Archived;
- a file becomes protected;
- storage capacity pressure requires earlier movement;
- evidence protection is removed and the file must return to regular storage.

### 11.2 Movement priority

Movement queue order:

1. files belonging to Archived sources or streams;
2. files reaching the Hot Storage retention limit;
3. files selected for early movement due to Hot Storage pressure.

Within each group, the effective DataSource/DataStream priority is considered first (`CRITICAL`, `HIGH`, `NORMAL`), with FIFO ordering within the same priority.

Capacity pressure increases the urgency of the relevant movement tasks.

### 11.3 Archiving schedule

The MVP checks the movement queue once per day.

Files are moved in small batches.

Additional movement may be started:

- manually by an Administrator;
- outside the regular schedule when Hot Storage reaches a critical capacity condition.

The queue scan interval is configurable.

### 11.4 Movement procedure

A movement operation follows this sequence:

1. Mark the file as pending movement.
2. Start the movement operation.
3. Copy the file to the destination zone.
4. Verify the destination checksum.
5. Update the current storage location.
6. Remove the source copy only after successful verification.

The source copy of the sanitized file must never be deleted before the destination copy is verified.

If a movement request is repeated:

- if the file is already in the requested destination zone, the request is treated as a no-op;
- if the file is in a different zone, a new movement operation is queued;
- the previous movement result remains part of the operation history in the Audit Log;
- the source copy is removed only after the new destination copy has been verified.

The current `storage_tier` identifies the file's actual storage zone and is used to determine whether a movement is necessary.

### 11.5 Movement failures

A failed movement may be retried automatically up to two times after the initial attempt.

Maximum automatic attempts: three in total.

After all automatic attempts fail:

- movement status becomes `MOVE_FAILED`;
- the file remains in its previous safe location;
- the failure reason is recorded;
- the operation is recorded in Audit Log;
- an Administrator may manually retry after resolving the cause.

### 11.6 Archived sources and streams

When a DataSource or DataStream becomes Archived:

- new uploads are blocked immediately;
- regular files are queued for Archive Storage;
- protected files are queued for Evidence Vault;
- the source or stream status changes immediately;
- file movement continues asynchronously.

The source or stream does not wait for all file movements to finish before becoming Archived.

If the destination zone lacks capacity, the file remains in its previous safe location and the movement failure is recorded.

## 12. Evidence Protection Lifecycle

### 12.1 Protection

A file may become protected when it is associated with a potentially relevant incident or when an authorized Analyst manually protects it.

Protection is represented by `is_protected`.

There is no separate Evidence priority.

The effective DataSource/DataStream priority is used for queue ordering where applicable. It does not change evidence retention.

### 12.2 Movement to Evidence Vault

When a file becomes protected:

- `is_protected` becomes true;
- the file is queued for movement to Evidence Vault;
- the sanitized file remains unchanged;
- the destination checksum is verified before the source copy is removed.

If movement fails or Evidence Vault has insufficient capacity, the file remains in its previous safe location and the problem is recorded.

Protection remains active even if movement has not completed.

### 12.3 Unprotection

Protected files are not automatically unprotected when an incident is closed.

An authorized Administrator or Analyst must explicitly remove protection.

Before unprotection:

- the system checks whether the file is still linked to an active investigation;
- unprotection is refused while an active investigation requires the evidence;
- the user must provide a reason;
- the operation is recorded in Audit Log.

After unprotection, the file leaves Evidence Vault through the normal movement process.

Destination rules:

- if the sanitized file is still within the Hot Storage period, it returns to Hot Storage;
- if the Hot Storage period has expired, it moves to Archive Storage;
- if its DataSource or DataStream is Archived, it moves to Archive Storage regardless of age.

The file remains in Evidence Vault until the destination copy has been verified.

### 12.4 Evidence access

Roles:

- Administrator
- Analyst
- Viewer

Metadata access follows role permissions.

Protected sanitized-file retrieval and decryption require separate permission.

Viewer has no protected-file download or decryption permission.

Analyst cannot delete evidence.

Deletion requires special authorization.

Every evidence retrieval or download must be recorded with:

- user;
- time;
- reason.

### 12.5 Exclusive evidence access

Only one user may actively retrieve or work with a protected sanitized file at a time.

Other users may view metadata and the current access holder but cannot access the file content.

Only roles permitted to retrieve or decrypt protected files may participate in exclusive evidence access:

1. Administrator — priority 3
2. Analyst — priority 2

Viewer is excluded from exclusive evidence access. A Viewer cannot request access, enter the waiting queue, or hold an access lock because this role has no protected-file download or decryption permission.

A higher-priority request may preempt a lower-priority holder after the current operation has safely completed or been cancelled.

Requests of the same priority are handled FIFO.

Users waiting for access can see:

- current holder;
- queue position;
- number of waiting requests.

An Administrator can see the full queue.

The five-minute timer starts only when another user requests access to a file already in use.

If the current holder does not release access within five minutes, the system safely completes or cancels the current operation and transfers access to the highest-priority waiting user.

A higher-priority request does not wait for the five-minute period.

A user may release access voluntarily, after which the next eligible user receives access.

The access mechanism must never interrupt an operation in the middle of an unsafe state.

The exact implementation of access locking and the waiting queue is an internal implementation decision; a separate Django model is not required unless implementation demonstrates the need.

## 13. Retention and Cleanup

The MVP distinguishes four related but separate concepts:

| Concept | Purpose | Default behavior |
|---|---|---|
| Hot archival eligibility | Determines when a file may move from Hot Storage to Archive Storage. | Eligible after 7 days from import; this is not a deletion deadline. |
| Standard deletion | Defines the ordinary automatic deletion deadline for an unprotected file. | `created_at + archive_retention_days` (90 days by default). |
| Evidence retention | Extends the standard deadline while a file is protected. | `max(standard_retention_until, protected_at + evidence_retention_days)`; `NULL` means no automatic deletion deadline while protected. |
| Cleanup policy `DAYS` | Adds a minimum age before an otherwise eligible file may be cleaned up. | Cannot shorten standard or evidence retention; uses the later of the applicable retention deadline and `created_at + cleanup_days`. |

Archival movement changes the storage zone, not the file's retention clock. Cleanup policies determine when eligible files are selected for deletion; they do not replace the standard or evidence retention rules.

### 13.1 Standard retention

Default retention:

- Hot Storage: 7 days before archival;
- Archive Storage: 90 days from original import date;
- Evidence Vault: indefinite while protected.

Hot retention determines archival eligibility, not the final deletion date.

The standard deletion deadline is:

`retention_until = created_at + archive_retention_days`

### 13.2 Protected evidence retention

When a file becomes protected and `evidence_retention_days` is configured:

`retention_until = max(standard_retention_until, protected_at + evidence_retention_days)`

If `evidence_retention_days = NULL`, no automatic deletion deadline is assigned while the file is protected.

After authorized unprotection, the Evidence Retention deadline no longer applies. The standard deadline is recalculated from the original import date:

`retention_until = created_at + archive_retention_days`

The unprotection operation does not reset `created_at` or start a new retention period. If the recalculated standard deadline has already passed, the file becomes eligible for cleanup under the applicable cleanup policy.

Moving or restoring a file does not reset its retention period.

### 13.3 NULL retention

`retention_until = NULL` means that the file has no automatic deletion deadline.

This does not prevent authorized manual deletion under the applicable permissions and evidence rules.

### 13.4 Cleanup policies

Cleanup criteria may be configured per storage zone:

- `DEFAULT`
- `COUNT`
- `SIZE`
- `DAYS`

Definitions:

- `DEFAULT`: standard retention and FIFO cleanup.
- `COUNT`: retain the configured number of files; remove only eligible files until the target is reached.
- `SIZE`: retain the configured total size; remove only eligible files until the target is reached.
- `DAYS`: set a minimum age before cleanup eligibility, without shortening standard retention.

For `DAYS`:

`deletion_eligible_at = max(retention_until, created_at + cleanup_days)`

Files with `retention_until = NULL` are not eligible for automatic deletion.

### 13.5 Cleanup order

Cleanup considers only files eligible for deletion and not protected by Evidence Protection.

Expired files are considered first.

When capacity is needed, eligible unprotected files are removed FIFO, oldest first.

Protected evidence is never automatically deleted. A damaged protected file whose integrity state is `PROBLEM` is also excluded from automatic retention and capacity cleanup.

If restoration of a damaged protected file fails, an Administrator may initiate manual deletion only with the required special deletion permission and a recorded reason. Deletion is prohibited while the file remains associated with an active incident or investigation, or while its evidence protection remains in force. The applicable protection or investigation hold must first be formally cleared. The manual deletion and its authorization are recorded in the Audit Log.

If no eligible files can be removed safely, the system warns the Administrator and refuses new storage.

### 13.6 Manual deletion

Manual deletion is subject to role permissions and evidence protection.

A protected file may be manually deleted only after an authorized unprotection operation has formally cleared its evidence protection and any active investigation hold. The user performing deletion must have the required special deletion permission and provide a reason.

All deletion operations are recorded in Audit Log.

## 14. Audit Requirements

The global Audit Log records relevant user and system operations.

At minimum, the following operations must be audited:

- upload attempts and rejections;
- duplicate upload attempts;
- changes to source and stream status affecting imports;
- processing retries and administrative authorizations;
- processing cancellation;
- evidence protection and unprotection;
- evidence retrieval and downloads;
- movement failures and manual retries;
- integrity failures and backup restoration;
- automatic and manual deletion;
- storage quota and policy changes;
- ingestion stop and resume events;
- evidence access handoffs where relevant.

A separate storage operation journal is not required for the MVP.

Technical state is maintained in Import and ImportAttempt records.

Audit Log retention is managed separately from file retention.

If a user account is deleted, user references may become null, but the Audit Log must preserve the historical actor identifier and name.

## 15. Security and Reliability Requirements

### 15.1 Encryption-key availability boundary

The MVP must detect whether the encryption key required to access protected evidence is available.

If the required key is unavailable:
- decryption and protected-file content access are blocked;
- encrypted files remain unchanged;
- the condition is recorded in the Audit Log;
- Self-Diagnostics reports the key-availability problem;
- an authorized Administrator handles recovery.

This section defines an operational availability requirement only. The cryptographic design (algorithms, key generation, key storage, backup mechanism, key hierarchy, and rotation) is a separate implementation/security design decision and must not be inferred from the file lifecycle model.

- Sanitized files are immutable after acceptance.
- The checksum of the sanitized file is retained and verified after storage, movement, and restoration.
- Processing never modifies the permanently stored sanitized file.
- Failed processing does not automatically delete the sanitized file.
- Protected evidence is not automatically deleted.
- File movement must verify the destination before removing the source copy.
- Failed movement leaves the file in its previous safe location.
- Missing encryption keys block decryption but do not cause file deletion.
- Upload acceptance must use transactional checks to prevent status and capacity races.
- Storage limits must be enforced at both application and request layers.
- All timestamps are timezone-aware UTC.
- Relevant operations are recorded in Audit Log.

## 16. MVP Acceptance Test Scenarios

The following scenarios define minimum observable behavior for the MVP. They are behavioral acceptance tests; exact Django test classes and fixtures are implementation details.

### 16.1 Source and stream lifecycle

1. **Disabled DataSource:** Given an `ACTIVE` DataSource with an `ACTIVE` DataStream, disabling the DataSource blocks a new upload through that stream. The DataStream status remains `ACTIVE`.
2. **Reactivation:** Reactivating the DataSource restores upload availability only for child streams whose own status is `ACTIVE`.
3. **Disabled child stream:** With an `ACTIVE` DataSource, a `DISABLED` child DataStream rejects uploads while sibling `ACTIVE` streams remain available.
4. **Archived DataSource:** Archiving a DataSource archives its child streams and rejects uploads through all of them.
5. **Archived child stream:** An `ARCHIVED` DataStream rejects uploads even when its parent DataSource is `ACTIVE`.
6. **Invalid combination:** Any combination other than an `ACTIVE` DataSource and an `ACTIVE` DataStream rejects upload.

### 16.2 Duplicate uploads

1. Uploading identical content to the same DataStream when an accepted Import already exists in `UPLOADED`, `QUEUED`, `PROCESSING`, or `COMPLETED` is rejected as a duplicate.
2. The same content may be uploaded to a different DataStream.
3. A previous `FAILED` or `REJECTED` Import does not block a new upload.
4. Concurrent identical uploads to the same DataStream cannot both be accepted.

### 16.3 Storage overflow

1. When the applicable storage quota or total capacity cannot accommodate a file, the upload is rejected and no permanent file is stored.
2. Protected evidence is not automatically deleted to make room.
3. Once sufficient capacity is available and admission rules are satisfied, ingestion can resume.

### 16.4 Evidence protection and unprotection

1. Protecting an accepted file marks it protected and queues movement to Evidence Vault; a failed move does not clear protection or delete the source copy.
2. A protected file is excluded from automatic retention and capacity cleanup.
3. Unprotection requires an authorized user and a recorded reason; an active investigation hold prevents unprotection.
4. After authorized unprotection, the standard deletion deadline is recalculated from the original `created_at`; the import date is not reset.

### 16.5 Integrity failure and recovery

1. A mismatch against `stored_checksum` sets `integrity_status = PROBLEM`, blocks processing, and records the failure.
2. A successful backup restoration returns integrity to `OK` only after the restored file matches the expected checksum.
3. A failed restoration leaves the file isolated in `PROBLEM`; automatic retention and capacity cleanup do not delete it.
4. Manual cleanup of an unrecoverable damaged file requires the specified special permission, a reason, and an Audit Log entry; active investigation/protection holds must first be cleared.

### 16.6 Reprocessing

1. Reprocessing a `COMPLETED` Import creates a new `ImportAttempt` and a new processing result.
2. Previous processing results remain available and unchanged.
3. The permanently stored sanitized file and its checksum remain unchanged by reprocessing.
4. The new attempt records its processor version and outcome.

## 17. Future Extensions

The following capabilities are outside the initial MVP:

- external log ingestion API;
- collection agents;
- multiple physical storage locations;
- advanced key management and key rotation;
- more advanced storage redundancy;
- full periodic integrity scans;
- parallel processing workers;
- advanced queue fairness;
- advanced evidence access management;
- automated storage capacity forecasting.

### Storage Capacity Forecasting

A future feature may analyze:

- incoming data rates per stream;
- storage accumulation rates;
- archive movement speed;
- current storage utilization;
- expected time until capacity thresholds are reached.

It may provide recommendations before a storage crisis occurs.

Example:

"At the current ingestion rate, Hot Storage may reach its critical threshold in approximately three days."

## 18. MVP Scope Summary

The MVP includes:

- single-file upload;
- file validation and rejection history;
- SHA-256 duplicate detection;
- immutable sanitized-file storage;
- separate cleaned log records;
- Hot Storage, Archive Storage, and Evidence Vault;
- configurable storage quotas and retention;
- priority-based upload admission;
- priority-based processing and movement queues;
- automatic processing after upload;
- manual retry and reprocessing;
- ImportAttempt history;
- evidence protection and controlled access;
- background file movement and integrity verification;
- automatic cleanup of eligible unprotected files;
- Audit Log integration;
- basic Self-Diagnostics for storage and encryption-key availability.

The architecture prioritizes a small number of models, clear application boundaries, and reliable file lifecycle management. More advanced infrastructure and automation are deferred until they are justified by actual implementation needs.