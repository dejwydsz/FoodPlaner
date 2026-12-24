# uruchamia testy doboru produktów (node) razem z resztą
import os,subprocess
r=subprocess.run(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'auchan_dobor_test.js')],capture_output=True,text=True)
print(r.stdout);print('FAIL node '+r.stderr[-600:] if r.returncode or 'BAD' not in r.stdout else '')
