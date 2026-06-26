import importlib
import sys

try:
    m = importlib.import_module('src.main')
    print('Imported app OK:', hasattr(m, 'app'))
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)

