from pathlib import Path

from app.storage.restore_service import (
    backup_restore_service,
    RestoreError,
)


def main():
    filename = input("Enter the full backup ZIP filename: ").strip()

    if not filename:
        print("Backup filename is required.")
        return

    print("\nWARNING: Stop the SovereignAI backend before restoring.")
    confirmation = input("Type RESTORE to continue: ").strip()

    if confirmation != "RESTORE":
        print("Restore cancelled.")
        return

    try:
        result = backup_restore_service.restore_full_backup(filename)
        print("\nRestore completed.")
        print(result)

    except RestoreError as exc:
        print(f"\nRestore failed: {exc}")


if __name__ == "__main__":
    main()
