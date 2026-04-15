# BROKEN TUNES

Rockola digital para uso interno del bar "El Sótano".  
Funciona offline, corre en la máquina del local.

---

## Stack

- Backend: Python + Flask
- Base de datos: MySQL
- Frontend: HTML + JS vanilla

---

## Estructura
```
src/
├── __init__.py       # Factory y registro de rutas
├── config.py         # Variables de entorno centralizadas
├── models/           # Entidades (Song, Artist, User)
├── repositories/     # Acceso a MySQL
├── routes/           # Endpoints HTTP
├── services/         # Lógica de negocio
└── static/           # index.html, JS, CSS
main.py               # Entry point
upload_to_db.py       # CLI para subir canciones desde uploads/
backup_db.sql         # Dump de la base de datos
uploads/              # Archivos .mp3 y .b64 pendientes de subir
```

---

## Requisitos

- Python 3.10+
- MySQL corriendo localmente
```bash
pip install -r requirements.txt
```

---

## Configuración

Crea un archivo `.env` en la raíz:
```env
DB_HOST=localhost
DB_USER=root
DB_PASS=
DB_NAME=broken_tunes
FLASK_ENV=development
FLASK_PORT=5000
```

---

## Ejecutar
```bash
# 1. Importar la base de datos
mysql -u root -p broken_tunes < backup_db.sql

# 2. Levantar el servidor
python main.py
```

Abrir `http://localhost:5000` en el navegador del bar.

Credenciales demo: `admin` / `1234`

---

## Añadir canciones

Colocar archivos `.mp3` o `.b64` en `uploads/` con el formato:
```
Artista - Título.mp3
```

Luego ejecutar:
```bash
python upload_to_db.py
```

Los archivos `.b64` se decodifican automáticamente antes de insertarse.

---

## Equipo

| Rol | Responsabilidad |
|---|---|
| Frontend | Interfaz y estilos |
| Backend | API y base de datos |
| Documentación | Instrucciones y notas |