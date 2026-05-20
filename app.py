import sqlite3
import pandas as pd
import os
import uuid

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    Response
)

from werkzeug.utils import secure_filename

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# =========================
# 🏠 INICIO
# =========================
@app.route('/')
def inicio():

    conexion = sqlite3.connect('stock.db')
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()

    buscar = request.args.get('buscar', '')
    mostrar = request.args.get('mostrar', 'todos')

    cursor.execute('''
    SELECT * FROM productos
    WHERE marca LIKE ?
    OR modelo LIKE ?
    OR talle LIKE ?
    ''', (
        f'%{buscar}%',
        f'%{buscar}%',
        f'%{buscar}%'
    ))

    productos = cursor.fetchall()

    if mostrar == 'bajo':
        productos = [p for p in productos if p['stock'] <= 2]

    productos = sorted(productos, key=lambda x: x['stock'])

    total_productos = len(productos)
    stock_total = sum(p["stock"] for p in productos)
    stock_bajo = sum(1 for p in productos if p["stock"] <= 2)

    conexion.close()

    return render_template(
        'index.html',
        productos=productos,
        total_productos=total_productos,
        stock_total=stock_total,
        stock_bajo=stock_bajo
    )


# =========================
# ➕ AGREGAR PRODUCTO
# =========================
@app.route('/agregar', methods=['GET', 'POST'])
def agregar():

    if request.method == 'POST':

        conexion = sqlite3.connect('stock.db')
        cursor = conexion.cursor()

        marca = request.form['marca']
        modelo = request.form['modelo']
        talle = int(request.form['talle'])
        precio = int(request.form['precio'])
        stock = int(request.form['stock'])

        imagen = request.files.get('imagen')

        nombre_imagen = ''

        if imagen:

            extension = imagen.filename.split('.')[-1]

            nombre_imagen = f"{uuid.uuid4()}.{extension}"

            ruta = os.path.join(
                app.config['UPLOAD_FOLDER'],
                nombre_imagen
            )

            imagen.save(ruta)

        cursor.execute('''
        INSERT INTO productos
        (marca, modelo, talle, precio, stock, imagen)

        VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            marca,
            modelo,
            talle,
            precio,
            stock,
            nombre_imagen
        ))

        cursor.execute('''
        INSERT INTO movimientos (accion, producto)
        VALUES (?, ?)
        ''', (
            'Producto agregado',
            f'{marca} {modelo}'
        ))

        conexion.commit()
        conexion.close()

        return redirect('/')

    return render_template('agregar.html')


# =========================
# ✏ EDITAR PRODUCTO
# =========================
@app.route('/editar/<int:id>', methods=['GET', 'POST'])
def editar(id):

    conexion = sqlite3.connect('stock.db')
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()

    if request.method == 'POST':

        marca = request.form['marca']
        modelo = request.form['modelo']
        talle = int(request.form['talle'])
        precio = int(request.form['precio'])
        stock = int(request.form['stock'])

        cursor.execute('''
        UPDATE productos
        SET
            marca = ?,
            modelo = ?,
            talle = ?,
            precio = ?,
            stock = ?
        WHERE id = ?
        ''', (
            marca,
            modelo,
            talle,
            precio,
            stock,
            id
        ))

        cursor.execute('''
        INSERT INTO movimientos (accion, producto)
        VALUES (?, ?)
        ''', (
            'Producto editado',
            f'{marca} {modelo}'
        ))

        conexion.commit()
        conexion.close()

        return redirect('/')

    cursor.execute(
        'SELECT * FROM productos WHERE id = ?',
        (id,)
    )

    producto = cursor.fetchone()

    conexion.close()

    return render_template(
        'editar.html',
        producto=producto
    )


# =========================
# 💰 VENDER
# =========================
@app.route('/vender/<int:id>')
def vender(id):

    conexion = sqlite3.connect('stock.db')
    cursor = conexion.cursor()

    cursor.execute(
        'SELECT * FROM productos WHERE id = ?',
        (id,)
    )

    producto = cursor.fetchone()

    if producto and producto[5] > 0:

        cursor.execute('''
        UPDATE productos
        SET stock = stock - 1
        WHERE id = ?
        ''', (id,))

        cursor.execute('''
        INSERT INTO ventas
        (producto_id, marca, modelo, precio)

        VALUES (?, ?, ?, ?)
        ''', (
            producto[0],
            producto[1],
            producto[2],
            producto[4]
        ))

        cursor.execute('''
        INSERT INTO movimientos (accion, producto)
        VALUES (?, ?)
        ''', (
            'Venta',
            f'{producto[1]} {producto[2]}'
        ))

    conexion.commit()
    conexion.close()

    return redirect('/')


# =========================
# 🗑 ELIMINAR
# =========================
@app.route('/eliminar/<int:id>')
def eliminar(id):

    conexion = sqlite3.connect('stock.db')
    cursor = conexion.cursor()

    cursor.execute(
        'SELECT * FROM productos WHERE id = ?',
        (id,)
    )

    producto = cursor.fetchone()

    cursor.execute(
        'DELETE FROM productos WHERE id = ?',
        (id,)
    )

    cursor.execute('''
    INSERT INTO movimientos (accion, producto)
    VALUES (?, ?)
    ''', (
        'Producto eliminado',
        f'{producto[1]} {producto[2]}'
    ))

    conexion.commit()
    conexion.close()

    return redirect('/')


# =========================
# 📊 VENTAS
# =========================
@app.route('/ventas')
def ventas():

    conexion = sqlite3.connect('stock.db')
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()

    cursor.execute('''
    SELECT
        ventas.id,
        ventas.marca,
        ventas.modelo,
        ventas.precio,
        ventas.fecha,
        productos.talle

    FROM ventas

    LEFT JOIN productos
    ON ventas.producto_id = productos.id

    ORDER BY ventas.fecha DESC
    ''')

    ventas = cursor.fetchall()

    cursor.execute(
        'SELECT COUNT(*) FROM ventas'
    )

    total_ventas = cursor.fetchone()[0]

    cursor.execute(
        'SELECT SUM(precio) FROM ventas'
    )

    ingresos_totales = cursor.fetchone()[0] or 0

    conexion.close()

    return render_template(
        'ventas.html',
        ventas=ventas,
        total_ventas=total_ventas,
        ingresos_totales=ingresos_totales
    )


# =========================
# 📁 EXPORTAR EXCEL
# =========================
@app.route('/exportar-ventas')
def exportar_ventas():

    conexion = sqlite3.connect('stock.db')

    df = pd.read_sql_query('''
    SELECT
        ventas.id,
        ventas.marca,
        ventas.modelo,
        ventas.precio,
        ventas.fecha

    FROM ventas

    ORDER BY fecha DESC
    ''', conexion)

    conexion.close()

    output = pd.ExcelWriter(
        'ventas.xlsx',
        engine='openpyxl'
    )

    df.to_excel(
        output,
        index=False,
        sheet_name='Ventas'
    )

    output.close()

    return Response(
        open('ventas.xlsx', 'rb').read(),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        headers={
            "Content-Disposition":
            "attachment;filename=ventas.xlsx"
        }
    )


# =========================
# 🕓 MOVIMIENTOS
# =========================
@app.route('/movimientos')
def movimientos():

    conexion = sqlite3.connect('stock.db')
    conexion.row_factory = sqlite3.Row
    cursor = conexion.cursor()

    cursor.execute('''
    SELECT * FROM movimientos
    ORDER BY fecha DESC
    ''')

    movimientos = cursor.fetchall()

    conexion.close()

    return render_template(
        'movimientos.html',
        movimientos=movimientos
    )


# =========================
# ▶ RUN
# =========================
if __name__ == '__main__':
    app.run(debug=True)