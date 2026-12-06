# North Star Bend 102: Rotate backup keys without losing old restores

## Why this bend

Bend 100 encrypted database backup artifacts with one configured key. Replacing that key made older encrypted backups unreadable unless the old value was copied back into the single-key setting. Rotation needs an overlap window where new backups use a fresh key while previous backups remain restorable.

## Shipped

- `SIGNAL_DESK_BACKUP_KEYRING_JSON` maps stable 1–64 character key IDs to 32-byte hexadecimal keys; `SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID` selects the key for new backups.
- New encrypted manifests record the selected key ID. Verification and restore select the matching configured key and fail closed if the ID is absent.
- Operators rotate by adding a new key ID, selecting it as active, creating and verifying a new backup, and retaining prior IDs while their backups remain in retention.
- Existing Bend 100 backups without a key ID use the `default` key ID. The legacy `SIGNAL_DESK_BACKUP_KEY` continues to map to `default`; configuring both legacy and keyring settings is rejected.
- `make init-local` now creates a mode-0600 keyring with a `local-v1` active key and Compose forwards both settings.

## Validation

The focused backup and bootstrap suites pass (9 passed total), including a two-key rotation, verification and restoration of old and new backups, legacy `default` compatibility, missing/wrong-key rejection, and private bootstrap settings. All six PostgreSQL 16 backup/recovery tests pass against a disposable database. `make -C platform validate` and `git diff --check` pass.

## Limits

The application stores key material in configured environment/secret values; it does not manage a KMS, automatically expire old backups, or decide when an old key is safe to remove. Operators remain responsible for external escrow, retention inventory, and revocation procedures. Removing a still-needed key makes its backups unrecoverable.

## Acceptance

- Newly encrypted backups identify the exact key ID needed for restore.
- During rotation, new backups use the active key while old backups remain verifiable and restorable with retained keys.
- Manifests predating key IDs remain restorable through the `default` key.
- The local bootstrap and Compose path provision the keyring privately and forward the active ID.
