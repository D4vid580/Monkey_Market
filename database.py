import sqlite3


DB_NAME='market.db'



def retornar_conexion():
    conexion=sqlite3.connect(DB_NAME)
    conexion.row_factory=sqlite3.Row
    return conexion

################## CREACION DE TABLAS##################
def crear_tablas():
    try:
        conexion=retornar_conexion()
        cursor=conexion.cursor()
        cursor.executescript('''
            CREATE TABLE IF NOT EXISTS usuarios(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cedula INTEGER NOT NULL,
                nombre TEXT NOT NULL,
                edad INTEGER NOT NULL,
                correo TEXT  NOT NULL,
                contrasenia TEXT NOT NULL,
                rol TEXT NOT NULL,
                fecha_registro TEXT DEFAULT (date('now'))
            );
            
            CREATE TABLE IF NOT EXISTS categorias(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT UNIQUE NOT NULL,
                descripcion TEXT
            );
            
            INSERT OR IGNORE INTO categorias(nombre,descripcion) VALUES
                ('Lacteos', 'leche,queso,huevos,yogur'),
                ('Carnes', 'pollo,vaca,cerdo'),
                ('Bebidas', 'jugos,gaseosas,agua'),
                ('Frutas', 'manzanas,bananas,peras,naranjas'),
                ('Verduras', 'tomate,locote,cebolla'),
                ('Panaderia', 'panes,tortas,galletitas'),
                ('Limpieza', 'detergente,jabon,desinfectante');
                            
                       
            CREATE TABLE IF NOT EXISTS productos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                categoria_id INTEGER NOT NULL,
                nombre TEXT NOT NULL,
                precio INTEGER NOT NULL,
                stock INTEGER NOT NULL,
                imagen TEXT,
                FOREIGN KEY (categoria_id) REFERENCES categorias(id)
            );
                       
            CREATE TABLE IF NOT EXISTS clientes(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_usuario INTEGER NOT NULL,
                telefono INTEGER NOT NULL,
                nombre TEXT NOT NULL,
                direccion TEXT NOT NULL,
                ciudad TEXT NOT NULL,
                FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
            );
                       
            CREATE TABLE IF NOT EXISTS pagos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_cliente INTEGER NOT NULL,
                estado_pago TEXT DEFAULT 'pendiente',
                total_a_pagar INTEGER NOT NULL,
                direccion_cliente TEXT NOT NULL,
                fecha_registro TEXT DEFAULT (date('now')),
                FOREIGN KEY (id_cliente) REFERENCES clientes(id)
            );
                       
            CREATE TABLE IF NOT EXISTS detalles_pagos(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pago INTEGER NOT NULL,
                id_producto INTEGER NOT NULL,
                cantidad INTEGER NOT NULL,
                precio_unitario INTEGER NOT NULL,
                sub_total REAL NOT NULL,
                FOREIGN KEY (id_pago) REFERENCES pagos(id),
                FOREIGN KEY (id_producto) REFERENCES productos(id)
            );
            CREATE TABLE IF NOT EXISTS carrito (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_cliente INTEGER NOT NULL,
                id_producto INTEGER NOT NULL,
                cantidad INTEGER NOT NULL DEFAULT 1,
                fecha TEXT DEFAULT (date('now')),
                FOREIGN KEY (id_cliente) REFERENCES clientes(id),
                FOREIGN KEY (id_producto) REFERENCES productos(id)
            )           
                       
        ''')
        print("Tablas creadas che kp 👍")
        conexion.commit()
    except Exception as error:
        print(f"Error al crear las tablas: {error}")
    finally:
        conexion.close()

################## FUNCIONES PARA EL CRUD ##################

def mostrar_todo():
    try:
        conexion=retornar_conexion()
        usuarios=conexion.execute(
            'SELECT * FROM usuarios',
        ).fetchall()
    except Exception as error:
        print(f"{error}")
    finally:
        conexion.close()
    return usuarios

def buscar_usuario_id(id):
    try:
        conexion=retornar_conexion()
        busqueda=conexion.execute('SELECT * FROM usuarios WHERE id=?',(id,)).fetchone()
        return busqueda
    except Exception as error:
        print(f"Error al buscar: {error}")
        return None
    finally:
        conexion.close()

def buscar_usuario(correo,contrasenia):
    try:
        conexion=retornar_conexion()
        busqueda=conexion.execute('SELECT * FROM usuarios WHERE correo=? AND contrasenia=?',(correo,contrasenia)).fetchone()
        return busqueda
    except Exception as error:
        print(f"Error al buscar: {error}")
        return None
    finally:
        conexion.close()
    

def nuevo_usuario(cedula,nombre,edad,correo,contrasenia,rol):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'INSERT INTO usuarios (cedula,nombre,edad,correo,contrasenia,rol) VALUES (?,?,?,?,?,?)',
            (cedula,nombre,edad,correo,contrasenia,rol)
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al crear nuevo usuario: {error}")
    finally:
        conexion.close()

def actualizar_usuario(id,cedula,nombre,edad,correo,contrasenia):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'UPDATE usuarios SET cedula=?, nombre=?, edad=?,correo=?,contrasenia=? WHERE id=?',
            (cedula,nombre,edad,correo,contrasenia,id)
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al actualizar usuario: {error}")
    finally:
        conexion.close()

def eliminar_usuario(id):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'DELETE FROM usuarios WHERE id=? ',(id,),
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al eliminar usuario: {error}")
    finally:
        conexion.close()

def cambiar_rol(id,rol):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'UPDATE usuarios SET rol=? WHERE id=?',
            (rol,id)
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al actualizar rol: {error}")
    finally:
        conexion.close()


def subir_productos(categoria_id,nombre,precio,stock,imagen):
    try:
        conexion=retornar_conexion()
        cursor=conexion.cursor()
        cursor.execute(
            'INSERT INTO productos (categoria_id,nombre,precio,stock,imagen) VALUES (?,?,?,?,?)',
            (categoria_id,nombre,precio,stock,imagen)
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al actualizar rol: {error}")
    finally:
        conexion.close()

def buscar_producto_id(id):
    try:
        conexion=retornar_conexion()
        busqueda=conexion.execute('SELECT * FROM productos WHERE id=?',(id,)).fetchone()
        return busqueda
    except Exception as error:
        print(f"Error al buscar: {error}")
        return None
    finally:
        conexion.close()

def actualizar_producto(id,categoria_id,nombre,precio,stock):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'UPDATE productos SET categoria_id=?, nombre=?, precio=?,stock=? WHERE id=?',
            (categoria_id,nombre,precio,stock,id)
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al actualizar producto: {error}")
    finally:
        conexion.close()

def eliminar_producto(id):
    try:
        conexion=retornar_conexion()
        conexion.execute(
            'DELETE FROM productos WHERE id=? ',(id,),
        )
        conexion.commit()
    except Exception as error:
        print(f"Error al eliminar producto: {error}")
    finally:
        conexion.close()


def todos_productos():
    try:
        conexion=retornar_conexion()
        productos=conexion.execute(
            'SELECT * FROM productos ORDER BY id',
        ).fetchall()
    except Exception as error:
        print(f"{error}")
    finally:
        conexion.close()
    return productos

def nombre_categorias():
    try:
        conexion=retornar_conexion()
        categorias=conexion.execute(
            'SELECT id,nombre FROM categorias ORDER BY nombre',
        ).fetchall()
    except Exception as error:
        print(f"{error}")
    finally:
        conexion.close()
    return categorias

def odernar_por_categorias():
    try:
        conexion=retornar_conexion()
        categorias=conexion.execute(
            'SELECT id,nombre FROM categorias ORDER BY id',
        ).fetchall()
    except Exception as error:
        print(f"{error}")
    finally:
        conexion.close()
    return categorias

def agregar_carrito(id_cliente, id_producto,cantidad):
    try:
        conexion=retornar_conexion()
        cursor=conexion.cursor()

        #Verificar si ya existe

        existe=cursor.execute(
            'SELECT * FROM carrito WHERE id_cliente=? AND id_producto=? ',
            (id_cliente,id_producto)
        ).fetchone()

        if existe:
            cursor.execute(
                'UPDATE carrito SET cantidad=cantidad + ? WHERE id_cliente=? AND id_producto=?',
                (cantidad,id_cliente,id_producto)
            )
        else:
            cursor.execute(
                'INSERT INTO carrito (id_cliente,id_producto,cantidad) VALUES (?,?,?)',
                (id_cliente,id_producto,cantidad)
            )
        conexion.commit()
    except Exception as error:
        print(f"Error al agregar carrito: {error}")
    finally:
        conexion.close()


def obtener_carrito(id_cliente):
    
    try:
        conexion = retornar_conexion()
        return conexion.execute('''
            SELECT carrito.id, carrito.cantidad, carrito.id_producto,
                   productos.nombre, productos.precio,
                   productos.imagen, productos.stock,
                   (carrito.cantidad * productos.precio) as subtotal
            FROM carrito
            JOIN productos ON carrito.id_producto = productos.id
            WHERE carrito.id_cliente = ?
        ''', (id_cliente,)).fetchall()
    except Exception as error:
        print(f'Error al obtener carrito: {error}')
        return []
    finally:
        if conexion:
            conexion.close()


def eliminar_del_carrito(id_carrito):
   
    try:
        conexion = retornar_conexion()
        conexion.execute('DELETE FROM carrito WHERE id=?', (id_carrito,))
        conexion.commit()
    except Exception as error:
        print(f'Error al eliminar del carrito: {error}')
    finally:
        if conexion:
            conexion.close()

def vaciar_carrito(id_cliente):
  
    try:
        conexion = retornar_conexion()
        conexion.execute('DELETE FROM carrito WHERE id_cliente=?', (id_cliente,))
        conexion.commit()
    except Exception as error:
        print(f'Error al vaciar carrito: {error}')
    finally:
        if conexion:
            conexion.close()

def crear_pago(id_cliente, total, direccion):
   
    try:
        conexion = retornar_conexion()
        cursor = conexion.cursor()
        cursor.execute('''
            INSERT INTO pagos (id_cliente, total_a_pagar, direccion_cliente, estado_pago)
            VALUES (?, ?, ?, 'pagado')
        ''', (id_cliente, total, direccion))
        conexion.commit()
        return cursor.lastrowid 
    except Exception as error:
        print(f'Error al crear pago: {error}')
        return None
    finally:
        if conexion:
            conexion.close()


def crear_detalle_pago(id_pago, id_producto, cantidad, precio_unitario):
  
    try:
        conexion = retornar_conexion()
        cursor = conexion.cursor()
        cursor.execute('''
            INSERT INTO detalles_pagos (id_pago, id_producto, cantidad, precio_unitario, sub_total)
            VALUES (?, ?, ?, ?, ?)
        ''', (id_pago, id_producto, cantidad, precio_unitario, cantidad * precio_unitario))
        conexion.commit()
    except Exception as error:
        print(f'Error al crear detalle: {error}')
    finally:
        if conexion:
            conexion.close()


def obtener_factura(id_pago):
    
    try:
        conexion = retornar_conexion()
        return conexion.execute('''
            SELECT 
                pagos.id,
                pagos.fecha_registro,
                pagos.total_a_pagar,
                pagos.direccion_cliente,
                pagos.estado_pago,
                usuarios.nombre as nombre_cliente,
                usuarios.correo,
                productos.nombre as nombre_producto,
                detalles_pagos.cantidad,
                detalles_pagos.precio_unitario,
                detalles_pagos.sub_total
            FROM pagos
            JOIN usuarios ON pagos.id_cliente = usuarios.id
            JOIN detalles_pagos ON pagos.id = detalles_pagos.id_pago
            JOIN productos ON detalles_pagos.id_producto = productos.id
            WHERE pagos.id = ?
        ''', (id_pago,)).fetchall()
    except Exception as error:
        print(f'Error al obtener factura: {error}')
        return []
    finally:
        if conexion:
            conexion.close()


def odernar_produc_categorias():
    try:
        conexion=retornar_conexion()
        categorias=conexion.execute(
            'SELECT * FROM productos ORDER BY categoria_id',
        ).fetchall()
    except Exception as error:
        print(f"{error}")
    finally:
        conexion.close()
    return categorias