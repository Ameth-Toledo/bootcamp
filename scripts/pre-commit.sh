#!/bin/bash
# Pre-commit hook - Ejecuta validaciones antes de hacer commit

set -e

echo "🔍 Ejecutando pre-commit checks..."

# 1. Verificar sintaxis de Python
echo "✓ Verificando sintaxis de Python..."
python -m py_compile app.py main.py upload_to_db.py src/*.py 2>/dev/null || {
    echo "✗ Error de sintaxis en Python"
    exit 1
}

# 2. Verificar que no hay archivos de secretos
echo "✓ Verificando archivos sensibles..."
if git diff --cached --name-only | grep -E "\.env|\.env\.local|secrets|password"; then
    echo "✗ ¡No commitear archivos de secretos!"
    exit 1
fi

# 3. Verificar que requirements.txt existe
echo "✓ Verificando requirements.txt..."
if [ ! -f "requirements.txt" ]; then
    echo "✗ requirements.txt no encontrado"
    exit 1
fi

# 4. Verificar que backup_db.sql existe
echo "✓ Verificando backup_db.sql..."
if [ ! -f "backup_db.sql" ]; then
    echo "✗ backup_db.sql no encontrado"
    exit 1
fi

echo ""
echo "✅ Todos los checks pasaron"
exit 0
