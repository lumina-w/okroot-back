# API supplements

The canonical API reference is generated from the DRF schema and rendered in
Swagger UI at `/api/schema/swagger/`. This file collects extended documentation
for behaviour that isn't fully captured by the schema (idempotency, batch
semantics, etc.).

---

## Offline sync

### Goal

The PWA frontend (`wavival/root-web`) buffers create operations made while
the device is offline. When the device reconnects it drains its queue
through the backend, expecting:

- exactly-once semantics per client-generated key (replays do not duplicate),
- first-in-first-out processing,
- per-operation error reporting (one bad op does not kill the whole batch),
- a 401 on JWT expiry so the user is forced to re-authenticate (no
  silent re-issuing).

### Idempotency key

Every offline-capable POST accepts an `idempotency_key` field (UUID v4,
generated client-side). The backend treats `(user, idempotency_key)` as the
de-duplication key:

- If no row matches → create the entity, stamp `idempotency_key` and
  `synced_at`, return `201`.
- If a row already matches → return the existing entity unchanged.

Idempotency is implemented in each app's `services.py`. Views and
serializers only forward the key.

The supported endpoints are:

| Endpoint                                  | Stored on             |
| ----------------------------------------- | --------------------- |
| `POST /api/scanner/analyze/`              | `ScanEntry`           |
| `POST /api/diary/entries/`                | `MealEntry`           |
| `POST /api/recipes/{id}/favorite/`        | `RecipeFavorite`      |

Each model gained two columns: `idempotency_key` (UUID, unique, nullable)
and `synced_at` (DateTime, nullable). Rows created via the regular online
flow (without an idempotency key) leave both NULL.

### Batch endpoint

```
POST /api/sync/batch/
Authorization: Bearer <access_token>
Content-Type: application/json
```

**Request**

```json
{
  "operations": [
    {
      "type": "meal",
      "endpoint": "/api/diary/entries/",
      "payload": {
        "meal_type": "lunch",
        "food_name": "Pollo con quinoa",
        "estimated_calories": 520
      },
      "idempotency_key": "8b6d6e6e-2eb5-4f5c-9b9b-1f3b3a3a3a3a"
    },
    {
      "type": "favorite",
      "endpoint": "/api/recipes/42/favorite/",
      "payload": { "recipe_id": 42 },
      "idempotency_key": "f0c3d7b1-3a6f-4e51-8a40-9c2c12345678"
    }
  ]
}
```

**Operation envelope**

| Field             | Type     | Required | Notes                                                       |
| ----------------- | -------- | -------- | ----------------------------------------------------------- |
| `type`            | string   | yes      | `scan`, `meal`, or `favorite`                               |
| `endpoint`        | string   | no       | Original target path; stored on `PendingOperation` for logs |
| `payload`         | object   | yes      | What the equivalent online POST body would carry            |
| `idempotency_key` | UUID v4  | yes      | Client-generated, unique per logical operation              |

A batch may contain up to **100** operations. Larger queues should be
chunked client-side.

**Response (`200 OK`)**

```json
{
  "data": {
    "synced": [
      {
        "index": 0,
        "idempotency_key": "8b6d6e6e-2eb5-4f5c-9b9b-1f3b3a3a3a3a",
        "type": "meal",
        "result": {
          "id": 17,
          "date": "2026-05-13",
          "meal_type": "lunch",
          "food_name": "Pollo con quinoa",
          "estimated_calories": 520,
          "idempotency_key": "8b6d6e6e-2eb5-4f5c-9b9b-1f3b3a3a3a3a",
          "synced_at": "2026-05-13T13:42:11Z"
        }
      }
    ],
    "failed": [
      {
        "index": 1,
        "idempotency_key": "f0c3d7b1-3a6f-4e51-8a40-9c2c12345678",
        "error": "Recipe 42 not found or not available."
      }
    ]
  },
  "message": "Sync batch processed."
}
```

`synced[].result` contains the full serialized entity (same shape as the
direct GET endpoint), so the client can reconcile its local state without a
follow-up request.

### Error model

| Failure mode                         | HTTP   | Behaviour                                                 |
| ------------------------------------ | ------ | --------------------------------------------------------- |
| Missing / invalid JWT                | `401`  | Client must re-authenticate via `/api/auth/login/`        |
| Refresh token expired                | `401`  | Same — refresh lifetime is 7 days, not extended for sync  |
| Envelope shape invalid               | `400`  | Top-level validation; nothing is processed                |
| Single op invalid                    | `200`  | Reported in `failed[]`, other ops continue                |
| Anthropic / DB transient error       | `200`  | Reported in `failed[]` with a generic message             |

The endpoint always returns `200` once the envelope is valid — per-op
results live in the `synced` / `failed` arrays.

### Retry & expiry semantics

- **Retries live on the client.** The server does not re-queue failed
  operations. The client should retry the `failed` items on its next sync
  attempt (typically with exponential backoff).
- **JWT lifetimes are unchanged.** Access tokens last 60 minutes, refresh
  tokens 7 days, both rotating on use. We intentionally do not extend
  these for offline use — a stale device must re-authenticate so the user
  isn't operating under a token they couldn't otherwise refresh.
- **Idempotent replays are always safe.** Posting the same
  `idempotency_key` returns the original entity. The client can replay a
  batch after a partial failure without worrying about duplication.

### Logging

Every operation processed through the batch endpoint writes a row to
`PendingOperation` (one per `idempotency_key`):

| Column           | Notes                                                              |
| ---------------- | ------------------------------------------------------------------ |
| `user`           | The authenticated user                                             |
| `idempotency_key`| Unique key (replays update the existing row, they don't insert)    |
| `operation_type` | `scan`, `meal`, `favorite`                                         |
| `endpoint`       | The path the client labelled the op with                           |
| `status`         | `synced` or `failed`                                               |
| `result_id`      | PK of the created entity (when `synced`)                           |
| `error`          | Free-text error message (when `failed`)                            |
| `created_at`     | Auto                                                               |
| `synced_at`      | Set when `status = synced`                                         |

Logs are written at INFO (`sync.batch.start` / `sync.batch.done`) and
WARNING (`sync.batch.op_failed`) levels.

### cURL example

```bash
curl -X POST https://root.up.railway.app/api/sync/batch/ \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "operations": [{
      "type": "meal",
      "endpoint": "/api/diary/entries/",
      "payload": {"meal_type": "snack", "food_name": "Banana"},
      "idempotency_key": "11111111-2222-3333-4444-555555555555"
    }]
  }'
```
