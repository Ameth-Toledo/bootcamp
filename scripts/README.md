# Docker, Git y Pre-commit Setup

## Docker Compose

Levanta la app con MySQL en contenedores:

```bash
docker-compose up -d
```

Servicios:
- **mysql**: Base de datos en puerto 3306
- **app**: Flask en puerto 5000

Detener:
```bash
docker-compose down
```

Revisar logs:
```bash
docker-compose logs -f app
docker-compose logs -f mysql
```

---

## Git Message Template

Se usa `.gitmessage` como template de commits. Configurar git:

```bash
git config commit.template .gitmessage
```

Formato de commits:
```
feat(api): agregar nuevo endpoint
fix(db): corregir conexión a MySQL
docs(readme): actualizar instrucciones
```

---

## Pre-commit Hooks

### Opción 1: Hooks manuales (simple)

Instalar:
```bash
bash scripts/setup-hooks.sh
```

Valida antes de cada commit:
- Sintaxis de Python
- No commitea archivos `.env`
- Verifica `requirements.txt` y `backup_db.sql`

### Opción 2: Pre-commit framework (recomendado)

Instalar:
```bash
pip install pre-commit
pre-commit install
```

Ejecutar manualmente:
```bash
pre-commit run --all-files
```

Valida:
- Trailing whitespace
- EOF fixer
- JSON/YAML válido
- Archivos grandes (>1MB)
- Conflictos de merge
- **Black** (format Python)
- **Flake8** (lint)
- **isort** (import sorting)
