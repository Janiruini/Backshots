import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import lib,fnmatch
for m in ('loops','foley','creatures','fx','boss','studio'):
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)),m+'.py')): __import__(m)
a=(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or ['*']
os.makedirs(lib.OUT,exist_ok=True); import traceback
for k in lib.REG:
    if any(fnmatch.fnmatch(k,p) for p in a):
        try: lib.render([k])
        except Exception: print('FAIL',k); traceback.print_exc()
