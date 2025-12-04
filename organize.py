import os
import shutil
import time
from datetime import datetime, timedelta
from pathlib import Path

# --- Configuration ---

# 1. Define the target directory (Downloads folder)
DOWNLOADS_PATH = Path.home() / "Dowoads"

# 2. File Extension Mapping to Folder Names
EXTENSION_MAP = {
    # Documents
    '.pdf': 'Documents/PDFs', '.doc': 'Documents/Word', '.docx': 'Documents/Word',
    '.xls': 'Documents/Excel', '.xlsx': 'Documents/Excel', '.ppt': 'Documents/PowerPoint',
    '.pptx': 'Documents/PowerPoint', '.txt': 'Documents/Text', '.epub': 'Documents/Ebooks',

    # Images
    '.jpg': 'Images', '.jpeg': 'Images', '.png': 'Images', '.gif': 'Images',
    '.svg': 'Images', '.ico': 'Images', '.webp': 'Images',

    # Videos & Audio
    '.mp4': 'Media/Videos', '.mov': 'Media/Videos', '.avi': 'Media/Videos',
    '.mp3': 'Media/Audio', '.wav': 'Media/Audio', '.mkv': 'Media/Videos',

    # Compressed & Installers
    '.zip': 'Archives', '.rar': 'Archives', '.7z': 'Archives',
    '.exe': 'Installers', '.dmg': 'Installers', '.pkg': 'Installers', '.msi': 'Installers',
    '.apk': 'Installers/APK',

    # Code/Data
    '.py': 'Code/Scripts', '.json': 'Code/Data', '.csv': 'Data/CSV', '.log': 'Temporary/Logs',
}

# 3. Cleanup Configuration
AGE_THRESHOLD_DAYS = 30
TEMPORARY_EXTENSIONS = ['.tmp', '.crdownload', '.part', '.download']
# Files with these extensions will be DELETED immediately if found, regardless of age.

# --- Core Functions ---

def get_category_folder(file: Path) -> Path:
    """Determines the target folder path based on file extension."""
    suffix = file.suffix.lower()
    category_path_str = EXTENSION_MAP.get(suffix, 'Miscellaneous/Others')
    return DOWNLOADS_PATH / category_path_str

def organize_files():
    """Scans the Downloads folder and moves files into organized categories."""
    print(f"--- Starting File Organization in: {DOWNLOADS_PATH} ---")
    files_moved = 0
    
    for item in DOWNLOADS_PATH.iterdir():
        if item.is_file() and not item.name.startswith('.'):
            # Check for temporary files for immediate deletion
            if item.suffix.lower() in TEMPORARY_EXTENSIONS:
                try:
                    item.unlink()  # Use unlink() to delete the file
                    print(f"[CLEAN] Deleted temporary file: {item.name}")
                except Exception as e:
                    print(f"Error deleting temporary file {item.name}: {e}")
                continue # Skip moving it
                
            # Move and categorize the rest
            target_dir = get_category_folder(item)
            target_file = target_dir / item.name
            
            try:
                # 1. Ensure the destination directory exists
                target_dir.mkdir(parents=True, exist_ok=True)
                
                # 2. Move the file
                shutil.move(str(item), str(target_file))
                # print(f"Moved: {item.name} -> {target_dir.relative_to(DOWNLOADS_PATH)}") # Optional detail
                files_moved += 1
                
            except shutil.Error as e:
                # This catches errors like destination file already exists
                print(f"[SKIP] File already exists or error moving {item.name}: {e}")
            except Exception as e:
                print(f"[ERROR] Failed to move {item.name}: {e}")

    print(f"--- Organization Complete. Files Moved: {files_moved} ---")


def cleanup_old_files():
    """Deletes files older than the configured threshold from all subfolders."""
    print(f"\n--- Starting Cleanup of Files Older than {AGE_THRESHOLD_DAYS} Days ---")
    files_deleted = 0
    
    # Calculate the timestamp threshold
    threshold_date = datetime.now() - timedelta(days=AGE_THRESHOLD_DAYS)
    
    # Use rglob to recursively find files in subdirectories, excluding the root Downloads folder
    for item in DOWNLOADS_PATH.rglob('*'):
        if item.is_file():
            try:
                # Get the last modified time (st_mtime is in seconds since epoch)
                modified_timestamp = item.stat().st_mtime
                modified_date = datetime.fromtimestamp(modified_timestamp)
                
                if modified_date < threshold_date:
                    item.unlink() # Delete the file
                    print(f"[DELETE] Deleted: {item.name} (Modified: {modified_date.strftime('%Y-%m-%d')})")
                    files_deleted += 1
            except Exception as e:
                print(f"Error checking/deleting file {item.name}: {e}")

    print(f"--- Cleanup Complete. Files Deleted: {files_deleted} ---")


def remove_empty_folders():
    """Recursively removes empty folders left behind after organization/cleanup."""
    print("\n--- Removing Empty Folders ---")
    folders_removed = 0
    
    # We iterate from sub-directories up to the root to ensure nested empty folders are removed
    for root, dirs, files in os.walk(DOWNLOADS_PATH, topdown=False):
        # Prevent deleting the root Downloads folder itself
        if Path(root) == DOWNLOADS_PATH:
            continue
            
        # If the directory is empty
        if not dirs and not files:
            try:
                os.rmdir(root)
                print(f"[REMOVED] Empty folder: {Path(root).relative_to(DOWNLOADS_PATH)}")
                folders_removed += 1
            except OSError as e:
                # Handles cases where folder might still be in use
                print(f"Error removing folder {root}: {e}")
                
    print(f"--- Empty Folder Cleanup Complete. Folders Removed: {folders_removed} ---")


if __name__ == "__main__":
    # 1. Organize all files into categories
    organize_files()
    
    # 2. Delete files in subfolders that are older than the threshold
    cleanup_old_files()
    
    # 3. Clean up empty folders left by the moving/deleting process
    remove_empty_folders()

    print("\n✅ Downloads Folder Organization & Cleanup Script Finished!")