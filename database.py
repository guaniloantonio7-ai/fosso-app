import sqlite3
import os
from PIL import Image
import io

DB_PATH = os.path.join("data", "fosso.db")
IMG_DIR = os.path.join("data", "imagenes")
LOGOS_DIR = os.path.join("data", "logos_sedes")

def get_connection():
    os.makedirs("data", exist_ok=True)
    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(LOGOS_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Tabla dinámica de Operaciones, Fundos, Logos y Claves de Administración
    cur.execute("""
        CREATE TABLE IF NOT EXISTS sedes_operaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT NOT NULL,
            sub_sede TEXT NOT NULL,
            ruta_logo TEXT,
            clave_admin TEXT DEFAULT 'Fosso2026*',
            activo INTEGER DEFAULT 1,
            UNIQUE(operacion, sub_sede)
        )
    """)

    # Tabla Calidad & 5S
    cur.execute("""
        CREATE TABLE IF NOT EXISTS calidad_5s (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item INTEGER,
            operacion TEXT,
            sub_sede TEXT,
            hallazgo TEXT,
            foto_antes TEXT,
            accion_correctiva TEXT,
            foto_despues TEXT,
            responsable TEXT,
            estado TEXT,
            fecha_hallazgo TEXT,
            fecha_levantamiento TEXT
        )
    """)

    # Tabla Mantenimiento
    cur.execute("""
        CREATE TABLE IF NOT EXISTS inventario_maquinarias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT,
            sub_sede TEXT,
            codigo_tag TEXT,
            nombre_equipo TEXT,
            area_operativa TEXT,
            frecuencia_dias INTEGER,
            ultimo_mantenimiento TEXT,
            estado TEXT,
            anomalia TEXT,
            foto_estado TEXT
        )
    """)

    # Tabla Formatos (Checklists BPM / POES / Limpieza)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ssoma_checklists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT,
            sub_sede TEXT,
            tipo_checklist TEXT,
            sub_area TEXT,
            turno TEXT,
            fecha TEXT,
            total_conformes INTEGER,
            total_items INTEGER,
            observaciones TEXT,
            registrado_por TEXT
        )
    """)

    # Tabla SSOMA (Condiciones Inseguras)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS ssoma_condiciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT,
            sub_sede TEXT,
            descripcion_riesgo TEXT,
            nivel_criticidad TEXT,
            ubicacion TEXT,
            foto_evidencia TEXT,
            fecha_registro TEXT,
            registrado_por TEXT
        )
    """)

    # Tabla Capacitaciones 5 Minutos
    cur.execute("""
        CREATE TABLE IF NOT EXISTS charlas_5min (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT,
            sub_sede TEXT,
            fecha TEXT,
            hora TEXT,
            tema TEXT,
            instructor TEXT,
            num_asistentes INTEGER,
            foto_evidencia TEXT,
            foto_asistencia TEXT
        )
    """)

    # Tabla Notas / Directivas Gerenciales
    cur.execute("""
        CREATE TABLE IF NOT EXISTS notas_gerencia (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operacion TEXT,
            sub_sede TEXT,
            modulo TEXT,
            texto_nota TEXT,
            autor TEXT,
            cargo TEXT,
            fecha_hora TEXT
        )
    """)

    # Semilla inicial si la tabla de operaciones está vacía
    cur.execute("SELECT COUNT(*) as total FROM sedes_operaciones")
    if cur.fetchone()["total"] == 0:
        logo_uni = os.path.join("assets", "logo_unifrutti.png") if os.path.exists(os.path.join("assets", "logo_unifrutti.png")) else ""
        fundos_iniciales = [
            ("UNIFRUTTI", "Bomarea", logo_uni, "Uni2026*"),
            ("UNIFRUTTI", "Mosqueta", logo_uni, "Uni2026*"),
            ("UNIFRUTTI", "Hefei", logo_uni, "Uni2026*"),
            ("UNIFRUTTI", "Pirona", logo_uni, "Uni2026*"),
        ]
        cur.executemany("""
            INSERT INTO sedes_operaciones (operacion, sub_sede, ruta_logo, clave_admin, activo)
            VALUES (?, ?, ?, ?, 1)
        """, fundos_iniciales)

    conn.commit()
    conn.close()

def comprimir_y_guardar_foto(archivo_subido, prefijo="img"):
    if archivo_subido is None:
        return ""
    os.makedirs(IMG_DIR, exist_ok=True)
    try:
        img = Image.open(archivo_subido)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        # Redimensionamiento óptimo para evitar saturación de RAM en PDFs grandes
        max_ancho = 750
        if img.width > max_ancho:
            ratio = max_ancho / float(img.width)
            nuevo_alto = int(float(img.height) * ratio)
            img = img.resize((max_ancho, nuevo_alto), Image.Resampling.LANCZOS)

        nombre_archivo = f"{prefijo}_{os.urandom(5).hex()}.jpg"
        ruta_destino = os.path.join(IMG_DIR, nombre_archivo)
        img.save(ruta_destino, format="JPEG", quality=68, optimize=True)
        return ruta_destino
    except Exception:
        return ""

def guardar_logo_sede(archivo_subido, nombre_operacion):
    if archivo_subido is None:
        return ""
    os.makedirs(LOGOS_DIR, exist_ok=True)
    try:
        img = Image.open(archivo_subido)
        max_ancho = 400
        if img.width > max_ancho:
            ratio = max_ancho / float(img.width)
            nuevo_alto = int(float(img.height) * ratio)
            img = img.resize((max_ancho, nuevo_alto), Image.Resampling.LANCZOS)
        nombre_limpio = "".join(c for c in nombre_operacion if c.isalnum())
        ruta_destino = os.path.join(LOGOS_DIR, f"logo_{nombre_limpio}_{os.urandom(3).hex()}.png")
        img.save(ruta_destino, format="PNG", optimize=True)
        return ruta_destino
    except Exception:
        return ""
