import sqlite3

conexion = sqlite3.connect('stock.db')

cursor = conexion.cursor()

# =========================
# TABLA PRODUCTOS
# =========================
cursor.execute('''
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    marca TEXT,
    modelo TEXT,
    talle INTEGER,
    precio INTEGER,
    stock INTEGER,
    imagen TEXT
)
''')

# =========================
# TABLA VENTAS
# =========================
cursor.execute('''
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    producto_id INTEGER,
    marca TEXT,
    modelo TEXT,
    precio INTEGER,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# =========================
# TABLA MOVIMIENTOS
# =========================
cursor.execute('''
CREATE TABLE IF NOT EXISTS movimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    accion TEXT,
    producto TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# =========================
# AGREGAR COLUMNA IMAGEN
# =========================
try:

    cursor.execute('''
    ALTER TABLE productos
    ADD COLUMN imagen TEXT
    ''')

except:
    pass

conexion.commit()
conexion.close()

print("Base de datos actualizada correctamente")