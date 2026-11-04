"""Compatibility entrypoint; maintained implementation lives in produccion-audiovisual."""
from pathlib import Path
import runpy
if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).resolve().parents[2] / 'produccion-audiovisual/scripts/plan_invalidacion.py'), run_name='__main__')
