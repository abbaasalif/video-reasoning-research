"""One optional processor dependency for SmolVLM2 in the Colab runtime."""
import sys,subprocess,importlib.util,importlib.metadata
if not importlib.util.find_spec('num2words'):
    subprocess.run([sys.executable,'-m','pip','install','--quiet','--disable-pip-version-check','num2words==0.5.14'],check=True)
print('num2words',importlib.metadata.version('num2words'))
