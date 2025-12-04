# Code Snippet from Kiro for Age-Based Deletion Logic

# Kiro assisted in defining the correct way to calculate the modification time
# and compare it to a threshold date.
from datetime import datetime, timedelta
import os
from pathlib import Path

AGE_THRESHOLD_DAYS = 30
threshold_date = datetime.now() - timedelta(days=AGE_THRESHOLD_DAYS)

# The core comparison logic Kiro suggested:
def check_file_age(file_path: Path):
    modified_timestamp = file_path.stat().st_mtime
    modified_date = datetime.fromtimestamp(modified_timestamp)
    
    if modified_date < threshold_date:
        # file_path.unlink()  # Use unlink() to delete the file
        print(f"File {file_path.name} is old enough to delete.")
    else:
        print(f"File {file_path.name} is recent.")
        
# Kiro also confirmed the use of shutil.move over os.rename for moving files across drives:
import shutil
# shutil.move(str(source_path), str(destination_path))