import subprocess
import os

# CONFIGURACIÓN
ARCHIVO_APP = "app.py"
PYTHON_EXE = "python" # Asegúrate de que este es tu comando de python

results = {"pylint": "❌ ERROR", "mypy": "❌ ERROR", "radon": "⚠️ No data", "bandit": "❌ ERROR"}

print("=" * 70)
print("🚀 EJECUTANDO ANÁLISIS ESTÁTICO - BROKEN TUNES")
print("=" * 70)

# === PYLINT ===
print("\n📊 [1] PYLINT (Calidad de Código)")
try:
    cmd = [PYTHON_EXE, "-m", "pylint", ARCHIVO_APP]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    for line in result.stdout.split("\n"):
        if "Your code has been rated" in line:
            results["pylint"] = line.strip()
            break
    print(f"⭐ Resultado: {results['pylint']}")
except Exception as e:
    print(f"❌ Error en Pylint: {str(e)[:50]}")

# === MYPY ===
print("\n🔷 [2] MYPY (Verificación de Tipos)")
try:
    cmd = [PYTHON_EXE, "-m", "mypy", ARCHIVO_APP]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    results["mypy"] = "✅ PASS" if result.returncode == 0 else "⚠️ ISSUES DETECTED"
    print(f"✓ Estado: {results['mypy']}")
except Exception as e:
    print(f"❌ Error en Mypy: {str(e)[:50]}")

# === RADON ===
print("\n📈 [3] RADON (Complejidad Ciclomática)")
try:
    cmd = [PYTHON_EXE, "-m", "radon", "cc", ARCHIVO_APP, "-s"]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode == 0 and result.stdout.strip():
        # Tomamos la función más compleja para el resumen
        lines = result.stdout.strip().split('\n')
        complexity_data = [l.strip() for l in lines if any(mark in l for mark in [' - A', ' - B', ' - C', ' - D'])]
        if complexity_data:
            results["radon"] = complexity_data[0]
            print(result.stdout.strip())
except Exception as e:
    print(f"❌ Error en Radon: {str(e)[:50]}")

# === BANDIT ===
print("\n🔒 [4] BANDIT (Seguridad)")
try:
    cmd = [PYTHON_EXE, "-m", "bandit", ARCHIVO_APP]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if "No issues identified" in result.stdout:
        results["bandit"] = "✅ 0 Issues (Seguro)"
    else:
        results["bandit"] = "⚠️ Posibles Vulnerabilidades"
    print(f"✓ Estado: {results['bandit']}")
except Exception as e:
    print(f"❌ Error en Bandit: {str(e)[:50]}")

# === RESUMEN FINAL ===
print("\n" + "=" * 70)
print("📋 RESUMEN TÉCNICO PARA REPORTE")
print("=" * 70)
print(f"• Calidad (Pylint):    {results['pylint']}")
print(f"• Tipos (Mypy):        {results['mypy']}")
print(f"• Complejidad (Radon): {results['radon']}")
print(f"• Seguridad (Bandit):  {results['bandit']}")
print("=" * 70)
print("✓ Análisis completado con éxito")
print("=" * 70)