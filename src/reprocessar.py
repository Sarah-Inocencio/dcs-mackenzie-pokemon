import subprocess, sys

for etapa in ["src/silver.py", "src/gold.py"]:
    print("==> rodando", etapa)
    r = subprocess.run([sys.executable, etapa])
    if r.returncode != 0:
        sys.exit(f"falhou em {etapa}")
print("reprocessamento concluido")