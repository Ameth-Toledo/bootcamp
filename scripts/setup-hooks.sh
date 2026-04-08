#!/bin/bash
# Script de setup para git hooks

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
HOOKS_DIR="$PROJECT_DIR/.git/hooks"

echo "📦 Configurando git hooks..."

# Crear directorio de hooks si no existe
mkdir -p "$HOOKS_DIR"

# Copiar pre-commit hook
cp "$SCRIPT_DIR/pre-commit.sh" "$HOOKS_DIR/pre-commit"
chmod +x "$HOOKS_DIR/pre-commit"

echo "✅ Git hooks configurados"
echo ""
echo "Hooks instalados:"
echo "  - pre-commit: valida Python, busca secretos, verifica archivos críticos"
echo ""
echo "Para instalar pre-commit framework:"
echo "  pip install pre-commit"
echo "  pre-commit install"
