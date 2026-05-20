import sqlite3

conexion = sqlite3.connect('stock.db')

cursor = conexion.cursor()

try:

    cursor.execute('''
    ALTER TABLE productos
    ADD COLUMN imagen TEXT
    ''')

    print("Columna imagen agregada correctamente")

except Exception as error:

    print("La columna probablemente ya existe")
    print(error)

conexion.commit()
conexion.close()