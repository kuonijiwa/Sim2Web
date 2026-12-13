from bench import *
install=json.loads((OUT/'wheel.json').read_text())['installed']
env={**os.environ,'PYTHONPATH':install+os.pathsep+os.environ['PYTHONPATH']}
run('checks/installed_tests',[sys.executable,'-m','pytest','-q'],env=env)
