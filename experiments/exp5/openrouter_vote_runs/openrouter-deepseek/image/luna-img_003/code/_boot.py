import os, sys, subprocess

def ensure():
    try:
        import numpy, PIL  # noqa
        return
    except Exception:
        pass
    venv = '/workspace/.venv'
    py = os.path.join(venv, 'bin', 'python')
    if not os.path.exists(py):
        subprocess.run(['uv', 'venv', '--python', '3.12', venv], check=True)
    subprocess.run(['uv', 'pip', 'install', '--python', py, 'pillow', 'numpy'], check=True)
    os.execv(py, [py] + sys.argv)
