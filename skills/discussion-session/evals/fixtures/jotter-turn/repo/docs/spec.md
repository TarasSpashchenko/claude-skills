# Jotter — Product Spec (v1)

Status: draft · Owner: Product (Lena Ortiz) · Updated: 2026-09-20

## 1. Overview

Jotter is a note-taking app for iOS and Android. Users write notes, attach files, and sync across devices.

- Offline editing: users can create and edit notes without a network; changes sync when the device reconnects.
- Attachments up to 25 MB per note.

## 2. Scope

In scope for v1: notes, attachments, sync, sharing by link.
Out of scope for v1: real-time co-editing, web client.

## 3. Functional requirements

- **FR-1 Create and edit notes.** Users create, edit and delete notes with rich text.
- **FR-2 Sync.** Notes sync across a user's devices within 5 seconds of a change.
- **FR-3 Offline editing.** While offline, edits are stored in the Offline queue on the device and replayed in order when connectivity returns.
- **FR-4 Sharing.** A note can be shared read-only by link.
- **FR-5 Attachment cache.** Opened attachments are cached on the device for 24 hours.
- **FR-6 Search.** Full-text search across the user's notes.
- **FR-7 Conflict merge.** When a device reconnects after offline edits, conflicting versions of a note are merged automatically; the user can restore either version.

## 4. Non-functional requirements

- **NFR-1 Transport security.** All data in transit uses TLS 1.3.
- **NFR-2 Encryption at rest.** Data stored on the device is encrypted with the platform keystore.
- **NFR-3 Performance.** Opening a note takes under 300 ms at p95.

## 5. Sync

Sync uses a per-note revision counter. A device sends its changes with the last revision it saw; the server rejects stale writes. When a device comes back online, it drains its offline queue before accepting server changes.

## 6. Acceptance tests

- **AT-1** Edit a note on phone A; it appears on phone B within 5 s (FR-2).
- **AT-2** Search finds a note by a word in its body (FR-9).
- **AT-3** A shared link opens the note read-only (FR-4).
- **AT-4** Edit a note in airplane mode, reconnect, and the edit syncs (FR-3).
- **AT-5** Conflicting offline edits on two devices merge, and both versions are restorable (FR-7).

## 7. Glossary

- **Offline queue** — the on-device list of edits made without connectivity, replayed on reconnect.
- **Revision counter** — the per-note number used to detect stale writes.
