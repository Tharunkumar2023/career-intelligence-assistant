# Security & Privacy Notes

This document describes the MVP's handling of uploaded resumes and job descriptions, recommended production controls, and how to delete data.

Local storage (MVP)
- Uploaded files are stored under `data/uploads/`.
- Chunked text is stored under `data/chunks/`.
- Vector DB (Chroma) persists data under `data/chroma/`.

PII guidance
- Resumes often contain personally identifiable information (PII). For any sensitive data, do not run this demo in a shared or public environment.
- In production, encrypt data-at-rest and in-transit, implement access controls, and minimize retention.

Data deletion
- The backend exposes a best-effort delete endpoint: `DELETE /api/data/delete/{file_id}`.
- This endpoint attempts to delete the uploaded PDF, the chunk file, and the Chroma collection named `chunks_{file_id}`.
- Use this endpoint to remove files after testing or per retention policy.

Retention policy (recommended)
- Default retention: remove user uploads after 7 days.
- For production, implement user consent and allow manual deletion via UI.

Recommended production controls
- Authentication & authorization for upload and deletion endpoints.
- Rate-limiting and virus scanning on file uploads.
- Audit logging for data access and deletion.
- Secrets management for model/API keys.
- Use a managed vector DB or secure self-hosted instance with network isolation.
