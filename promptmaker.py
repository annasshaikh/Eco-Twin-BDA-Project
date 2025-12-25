import os

# ==========================================
# CONFIGURATION
# ==========================================
OUTPUT_FILENAME = "project_context.txt"
ROOT_DIR = "."

# 1. Files in Root to EXCLUDE (Blacklist)
EXCLUDE_FILES = [
    "promptmaker.py", 
    "awscliv2.zip", 
    OUTPUT_FILENAME, # Don't read the output file itself
   "project_context.txt"
]

# 2. Specific extra files to include (Manual paths)
EXTRA_FILES = [
    "airflow_dags/daily_report.py",
    "airflow_dags/hdfs_archiver.py"
]

# 3. Directories where we want ALL files included
INCLUDE_ALL_FILES_IN_DIRS = [
    "realtime",
    "realtime/pages"
]

# ==========================================
# LOGIC TO BUILD THE FILE LIST
# ==========================================
files_to_read = []

# A. Add Root files (excluding directories and the blacklist)
print("Scanning root directory...")
for item in os.listdir(ROOT_DIR):
    if os.path.isfile(item):
        if item not in EXCLUDE_FILES:
            files_to_read.append(item)

# B. Add the specific manual files
print("Adding specific manual files...")
for item in EXTRA_FILES:
    if os.path.exists(item):
        files_to_read.append(item)
    else:
        print(f"Warning: Specific file not found: {item}")

# C. Add all files from 'realtime' directory
print("Scanning 'realtime' directory...")
for folder in INCLUDE_ALL_FILES_IN_DIRS:
    if os.path.exists(folder):
        for item in os.listdir(folder):
            full_path = os.path.join(folder, item)
            # Ensure it's a file, not a sub-folder
            if os.path.isfile(full_path):
                files_to_read.append(full_path)
    else:
        print(f"Warning: Directory not found: {folder}")


# ==========================================
# WRITING CONTENT TO FILE
# ==========================================
def write_output():
    print(f"\nFound {len(files_to_read)} files to process.")
    
    with open(OUTPUT_FILENAME, 'w', encoding='utf-8') as outfile:
        for filename in files_to_read:
            # Header
            print(f"Processing file: {filename}")
            outfile.write(f"File Name: {filename}\n")
            
            try:
                with open(filename, 'r', encoding='utf-8') as infile:
                    content = infile.read()
                    outfile.write(content)
            except UnicodeDecodeError:
                outfile.write("[ERROR: This appears to be a binary file (zip/image) and cannot be read as text.]")
            except FileNotFoundError:
                outfile.write("[ERROR: File not found during processing.]")
            except Exception as e:
                outfile.write(f"[ERROR: {str(e)}]")

            # Footer/Separator
            outfile.write("\n\n---------------\n\n")

    print(f"Done! All content written to: {OUTPUT_FILENAME}")

if __name__ == "__main__":
    write_output()