"""Run every prebuild step in order. Network-dependent steps fall back to committed data and never fail the build."""
import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
STEPS = [
    ["python3", "build_publications.py"],
    ["python3", "build_writing_index.py"],
    ["python3", "hash_and_stamp.py"],
    ["python3", "build_talks.py"],
    ["python3", "concordance.py"],
    ["python3", "build_music.py"],
    ["python3", "fetch_book_subjects.py"],
    ["python3", "build_constellation.py"],
    ["python3", "build_cv.py"],
    ["python3", "build_plates.py"],
    ["python3", "build_photos.py"],
]
for cmd in STEPS:
    if not (HERE / cmd[-1]).exists():
        print(f"skip {cmd[-1]} (not present yet)")
        continue
    print(f"== {cmd[-1]}")
    r = subprocess.run(cmd, cwd=HERE)
    if r.returncode != 0:
        sys.exit(f"prebuild step failed: {cmd[-1]}")
