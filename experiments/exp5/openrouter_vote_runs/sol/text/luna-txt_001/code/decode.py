import sys
from pathlib import Path
Path(sys.argv[1]).read_text()
print(Path(__file__).with_name('recovery.key').read_text())
