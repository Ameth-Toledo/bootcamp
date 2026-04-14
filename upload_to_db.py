# upload_to_db.py
# Herramienta para subir archivos desde uploads/ a la base de datos.
# - Archivos .mp3: se crean como nuevas canciones en la tabla songs
# - Archivos .b64: se decodifican y se crean como canciones en songs
# El nombre del archivo se usa para extraer título y artista.

import os
import base64
import mysql.connector
from dotenv import load_dotenv
import re

load_dotenv()

DB_CONFIG = {
    'host': os.getenv('DB_HOST'),
    'user': os.getenv('DB_USER'),
    'password': os.getenv('DB_PASS'),
    'database': os.getenv('DB_NAME')
}
print(f"Conectando a {DB_CONFIG['database']} en {DB_CONFIG['host']}...")
UPLOAD_DIR = 'uploads'

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def parse_filename(filename):
    """
    Extrae título y artista del nombre de archivo.
    Formatos esperados:
    - 'Artist - Title.mp3'
    - 'Title.mp3' (usa 'unknown artist')
    """
    # Remover extensión
    name = os.path.splitext(filename)[0]
    
    # Buscar patrón "Artist - Title"
    if ' - ' in name:
        parts = name.split(' - ', 1)
        artist = parts[0].strip()
        title = parts[1].strip()
    else:
        artist = 'unknown artist'
        title = name.strip()
    
    return title, artist

def get_or_create_artist(cur, conn, artist_name):
    """
    Busca o crea un artista y retorna su ID.
    """
    # Buscar artista existente
    cur.execute("SELECT id FROM artists WHERE name = %s", (artist_name,))
    row = cur.fetchone()
    
    if row:
        return row[0]
    
    # Crear nuevo artista
    cur.execute("INSERT INTO artists (name) VALUES (%s)", (artist_name,))
    conn.commit()
    return cur.lastrowid

def main():
    if not os.path.isdir(UPLOAD_DIR):
        print(f"Error: La carpeta '{UPLOAD_DIR}/' no existe.")
        print(f"   Crea la carpeta y coloca archivos .mp3 o .b64 ahí.")
        return
    
    files = [f for f in os.listdir(UPLOAD_DIR) if os.path.isfile(os.path.join(UPLOAD_DIR, f))]
    
    if not files:
        print(f"La carpeta '{UPLOAD_DIR}/' está vacía.")
        return
    
    print(f"Encontrados {len(files)} archivo(s) en '{UPLOAD_DIR}/'")
    print()
    
    conn = get_db()
    cur = conn.cursor()
    
    success_count = 0
    error_count = 0
    
    for filename in files:
        filepath = os.path.join(UPLOAD_DIR, filename)
        
        # Ignorar archivos que no son .mp3 o .b64
        if not (filename.endswith('.mp3') or filename.endswith('.b64')):
            print(f"Ignorando: {filename} (no es .mp3 ni .b64)")
            continue
        
        print(f"Procesando: {filename}")
        
        try:
            # Leer archivo
            with open(filepath, 'rb') as fh:
                data = fh.read()
            
            # Si es .b64, decodificar
            if filename.endswith('.b64'):
                try:
                    mp3_data = base64.b64decode(data)
                    print(f"   Decodificado base64 ({len(mp3_data)} bytes)")
                except Exception as e:
                    print(f"   Error decodificando base64: {e}")
                    error_count += 1
                    continue
            else:
                mp3_data = data
                print(f"   ✓ Archivo MP3 leído ({len(mp3_data)} bytes)")
            
            # Extraer título y artista del nombre de archivo
            title, artist_name = parse_filename(filename)
            print(f"   Título: '{title}' | Artista: '{artist_name}'")
            
            # Obtener o crear artista
            artist_id = get_or_create_artist(cur, conn, artist_name)
            print(f"   Artist ID: {artist_id}")
            
            # Verificar si ya existe la canción
            cur.execute(
                "SELECT id FROM songs WHERE title = %s AND artist_id = %s",
                (title, artist_id)
            )
            existing = cur.fetchone()
            
            if existing:
                print(f"   Ya existe canción con mismo título y artista (ID: {existing[0]})")
                print(f"      Saltando para evitar duplicados...")
                continue
            
            # Insertar en tabla songs
            insert_query = """
                INSERT INTO songs (title, artist_id, mp3_data) 
                VALUES (%s, %s, %s)
            """
            cur.execute(insert_query, (title, artist_id, mp3_data))
            conn.commit()
            song_id = cur.lastrowid
            
            print(f"   Insertado en songs (ID: {song_id})")
            success_count += 1
            print()
            
        except Exception as e:
            print(f"   Error: {e}")
            error_count += 1
            print()
    
    cur.close()
    conn.close()
    
    # Resumen
    print("=" * 50)
    print(f"Exitosos: {success_count}")
    print(f"Errores: {error_count}")
    print(f"Total procesados: {success_count + error_count}")
    print("=" * 50)

if __name__ == '__main__':
    main()