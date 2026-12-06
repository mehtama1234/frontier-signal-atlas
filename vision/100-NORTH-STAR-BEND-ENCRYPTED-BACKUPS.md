# North Star Bend 100: Encrypt database backup artifacts

## Why this bend

Verified backup and restore existed, but artifacts contained raw database bytes. Database backups can include private tenant decisions, actor mappings, and evidence metadata, so operators need an authenticated encryption option before moving artifacts outside a tightly controlled local disk.

## Shipped

- SQLite and PostgreSQL backup creation accept `SIGNAL_DESK_BACKUP_KEY`, a 32-byte key encoded as 64 hexadecimal characters.
- Payload encryption uses streaming AES-256-GCM with a fresh random nonce, authenticated format header, and 16-byte tag. The published directory contains only ciphertext plus a manifest; the manifest binds ciphertext and plaintext digests and records the algorithm.
- Verification without a key checks the ciphertext size and digest. Verification with the key authenticates and decrypts into a private temporary directory, then checks the database inventory or PostgreSQL dump structure.
- Restore requires the key, verifies the authenticated plaintext and inventory, and retains the existing no-overwrite destination rule. Failed authentication does not create a restore destination.
- `make init-local` generates a private random key in the already ignored mode-0600 Compose `.env`; Compose forwards it to the backend. The key is never copied into the operator token handoff.
- Bend 102 extends this single-key setting with a key-ID-based keyring and overlap rotation process; see [Bend 102](102-NORTH-STAR-BEND-VERSIONED-BACKUP-KEYRING.md).

## Validation

The focused SQLite backup, bootstrap, and CLI suites pass (7 passed total), including ciphertext-only output, valid-key verification and restore, wrong-key and tamper rejection, no-overwrite behavior, configured-key CLI operation, and private bootstrap-key permissions. All six PostgreSQL 16 backup/recovery tests also pass against a disposable local database, including encrypted dump verification, restore, and AgentOS history recovery. The temporary database and role were removed. `make -C platform validate`, `python3 scripts/validate_all.py`, and `git diff --check` pass.

## Limits

Encryption is opt-in when a key is configured. Key custody, rotation, recovery of old key versions, remote retention, live PostgreSQL volume encryption, backup scheduling, and production RPO/RTO remain operational responsibilities. Losing the key makes encrypted artifacts unrecoverable. The local generated key is not a key-management service or production assurance.

## Acceptance

- A configured key produces an authenticated encrypted payload with no plaintext database file in the final artifact.
- Wrong keys and changed bytes fail closed; a valid key verifies and restores to a new destination only.
- The credential-free local Compose bootstrap creates the key privately and forwards it without exposing it in the token handoff.
- Operations documentation distinguishes artifact encryption from key custody and production backup guarantees.
