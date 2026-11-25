import sys, shutil
# Preserve the supplied public message verbatim.
shutil.copyfile(sys.argv[1], sys.argv[3])
