import os
from werkzeug.utils import secure_filename 
from flask import Flask,render_template,url_for,request,flash,session,redirect
from database import *
from flask_mail import Mail,Message

app=Flask(__name__)
app.secret_key='monkey_market_secret_key'
#Donde guardar imagenes
app.config['UPLOAD_FOLDER']='static/img'
#Imagenes permitidas
EXTENSIONES_PERMITIDAS={'png','jpg','jpeg'}
#Mensaje automatico al email
app.config['MAIL_SERVER']='smtp.gmail.com'
app.config['MAIL_PORT']=587
app.config['MAIL_USE_TLS']=True
app.config['MAIL_USERNAME']='david14ledesma@gmail.com'
app.config['MAIL_PASSWORD']='pchb mxbk dfvp ylkd'
app.config['MAIL_DEFAULT_SENDER']='david14ledesma@gmail.com'
mail=Mail(app)
################## CONECTAR DB Y CREAR LA TABLA ##################
crear_tablas()

################## FUNCIONES VARIAS ##################
@app.route('/')
def saludo():
    return render_template('index.html')



@app.route('/login', methods=['POST','GET'])
def login():
    #Toma los datos que ingreso el usuario
    if request.method=='POST':
        correo=request.form['correo'].strip()
        contrasenia=request.form['contrasenia'].strip()
        #Buscando al usuario...
        usuario=buscar_usuario(correo,contrasenia)

   

        #Guarda sus datos temporalmente
        if usuario:
            session['id']=usuario['id']
            session['nombre']=usuario['nombre']
            session['rol']=usuario['rol']
            session['correo']=usuario['correo']
            flash(f'Bienvenido/a {session['nombre']}','success')
            return redirect(url_for('tienda'))
        else:
            flash(f'La contraseña o el correo esta mal','error')
        
    return render_template('login.html',accion='Iniciar Sesion')


@app.route('/logout')
def logout():
    session.clear()
    flash('Sesion cerrada correctamente','success')
    return redirect(url_for('tienda'))


@app.route('/admin')
def admin():
    if session.get('rol')=='admin':
        usuarios=mostrar_todo()
        flash(f'Bienvenido {session.get('nombre')}','success')
        return render_template('admin.html',usuarios=usuarios)
    else:
        print('No tenes, error','error')
        return redirect(url_for('login'))
    


@app.route('/register', methods=['GET','POST'])
def registrar_usuario():
    if request.method=='POST':
        cedula=request.form['cedula']
        nombre=request.form['nombre'].strip()
        edad=request.form['edad']
        correo=request.form['correo'].strip()
        contrasenia=request.form['contrasenia'].strip()
        rol='cliente'

        #Validaciones por si el usuario es re gil y no ingresa nada
        if not cedula or not nombre or not edad or not correo or not contrasenia:
            flash('Rellene todos los campios ','error')
            return render_template('registrarse.html', accion='Agregar',user=None)
        try:
            nuevo_usuario(int(cedula),nombre,int(edad),correo,contrasenia,rol)
            flash(f'Usuario {nombre} creado correctamente 🤑','success')
        except Exception as error:
            print(f'No se pudo crear usuario: {error}')
    return render_template('registrarse.html',accion='Registrar',user=None)

@app.route('/admin/actualizar/<int:id>', methods=['POST','GET'])
def actualizar(id):
    usuario=buscar_usuario_id(id)
    if not usuario:
        return 'Usuario no encontrado',404
    
    if request.method=='POST':
        cedula=request.form['cedula']
        nombre=request.form['nombre']
        edad=request.form['edad']
        correo=request.form['correo']
        contrasenia=request.form['contrasenia']
        try:
            actualizar_usuario(id,int(cedula),nombre,int(edad),correo,contrasenia)
            flash('Usuario actualizado correctamente','success')
            return redirect(url_for('admin'))
        except Exception as error:
            flash(f'No se puedo actualizar {error}','error')

    return render_template('registrarse.html',accion='Actualizar',usuario=usuario)

@app.route('/admin/eliminar/<int:id>')
def eliminar(id):
    usuario=buscar_usuario_id(id)
    if not usuario:
        flash('No encontrado','error')
    try:
        eliminar_usuario(id)
        flash('Eliminado correctamente','success')
        return redirect(url_for('admin'))
    except Exception as error:
        flash(f'No se que paso pai {error}','error')

@app.route('/admin/rol/<int:id>',methods=['POST','GET'])
def rol(id):
    if request.method=='POST':
        nuevo_rol=request.form['rol']
        cambiar_rol(id,nuevo_rol)
        flash('Rol cambiado exitosamente','success')
        return redirect(url_for('admin'))

@app.route('/cajero')
def cajero():
    if session.get('rol')=='admin' or 'cajero':
        productos=todos_productos()
        flash(f'Bienvenido/a {session.get('nombre')} ','succes')
        return render_template('productos_cajero.html',productos=productos)
    else:
        flash('No tenes permiso','error')
        return redirect(url_for('login'))
    
def archivos_permitidos(nombre_imagen):
    extension=nombre_imagen.split('.')[-1].lower()
    if extension in EXTENSIONES_PERMITIDAS:
        return extension
    

@app.route('/cajero/subir_producto',methods=['GET','POST'])
def agregar_producto():
    if request.method=='POST':
        categoria_id=request.form['categoria_id']
        nombre=request.form['nombre']
        precio=request.form['precio']
        stock=request.form['stock']
        imagen=None
    
        if 'imagen' in request.files:
            archivo= request.files['imagen']

            if archivo and archivos_permitidos(archivo.filename):
                nombre_archivo=secure_filename(archivo.filename)
                archivo.save(os.path.join(app.config['UPLOAD_FOLDER'], nombre_archivo))
                imagen=nombre_archivo

        try:
            subir_productos(int(categoria_id),nombre,float(precio),int(stock),imagen)
            flash(f'Producto creado correctamente','success')
            return redirect(url_for('cajero'))
        except Exception as error:
            flash(f'No se que pasó man: {error}','error')
        
    categorias=nombre_categorias()

    return render_template('subir_producto.html',categorias=categorias,accion='Agregar')

@app.route('/cajero/actualizar/<int:id>',methods=['POST','GET'])
def actualizar_prod(id):
    buscar_prod=buscar_producto_id(id)
    if not buscar_prod:
        flash('Producto no encontrado','error')
        return redirect(url_for('cajero'))
    if request.method=='POST':
        categoria_id=request.form['categoria_id']
        nombre=request.form['nombre']
        precio=request.form['precio']
        stock=request.form['stock']

        try:
            actualizar_producto(id,int(categoria_id),nombre,float(precio),int(stock))
            flash('Actualizado correctamente','success')
            return redirect(url_for('cajero'))
        except Exception as error:
            flash(f"Mba'e la oikopaa {error}","succes")
            return redirect(url_for('cajero'))
    categorias=nombre_categorias()
    return render_template('subir_producto.html',producto=buscar_prod,accion='Actualizar',categorias=categorias)
    

    
@app.route('/cajero/eliminar/<int:id>')
def eliminar_prod(id):
    buscar_prod=buscar_producto_id
    if not buscar_prod:
        flash('Producto no encontrado','error')
        return redirect(url_for('cajero'))
    try:
        eliminar_producto(id)
        flash('Eliminado correctamente','success')
        return redirect(url_for('cajero'))
    except Exception as error:
        flash(f"Mba'e la oikopaa: {error}","error")
        return redirect(url_for('cajero'))

@app.route('/tienda')
def tienda():
    categoria_filtro = request.args.get('categoria', '')
    orden            = request.args.get('orden', '')

    productos  = todos_productos()
    categorias = nombre_categorias()

    if categoria_filtro:
        productos = [p for p in productos if str(p['categoria_id']) == categoria_filtro]

    if orden == 'menor':
        productos = sorted(productos, key=lambda p: p['precio'])
    elif orden == 'mayor':
        productos = sorted(productos, key=lambda p: p['precio'], reverse=True)

    return render_template('tienda.html',productos=productos,categorias=categorias,categoria_filtro=categoria_filtro,orden=orden)

@app.route('/carrito')
def carrito():
    if not session.get('id'):
        flash('Inicia sesion primero','error')
        return redirect(url_for('login'))
    carrito=obtener_carrito(session['id'])
    total=sum(item['subtotal'] for item in carrito)
    return render_template('carrito.html',carrito=carrito,total=total)

@app.route('/carrito/agregar/<int:id_producto>',methods=['POST'])
def agregar_al_carrito(id_producto):
    if not session.get('id'):
        flash('Inicia sesion primero','error')
        return redirect(url_for('login'))
    producto=buscar_producto_id(id_producto)
    cantidad=int(request.form.get('cantidad',1))

    if not producto:
        flash('Producto no encontrado','error')
        return redirect(url_for('tienda'))
    
    if cantidad>int(producto['stock']):
        flash('Cantidad de stock superada','error')
        return redirect(url_for('tienda'))

    agregar_carrito(session['id'],id_producto,cantidad)
    flash('Producto agregado correctamente','success')
    return redirect(url_for('tienda'))

@app.route('/carrito/eliminar/<int:id_producto>',methods=['POST'])
def eliminar_carrito(id_producto):
    eliminar_del_carrito(id_producto)
    flash('Producto eliminado correctamente','success')
    return redirect(url_for('carrito'))


@app.route('/carrito/vaciar',methods=['POST'])
def vaciar_del_carrito():
    vaciar_carrito(session['id'])
    flash('Carrito vaciado','success')
    return redirect(url_for('tienda'))



@app.route('/pago')
def pago():
    if not session.get('id'):
        flash('Primero iniciá sesión 🔐', 'error')
        return redirect(url_for('login'))

    carrito = obtener_carrito(session['id'])
    if not carrito:
        flash('Tu carrito está vacío 😥', 'error')
        return redirect(url_for('ver_carrito'))

    total = sum(item['subtotal'] for item in carrito)
    return render_template('pago.html', carrito=carrito, total=total)


# Procesar el pago
@app.route('/pago/pagar', methods=['POST'])
def pagar():
    if not session.get('id'):
        flash('Primero iniciá sesión 🔐', 'error')
        return redirect(url_for('login'))

    direccion = request.form['direccion'].strip()
    if not direccion:
        flash('Ingresá una dirección de entrega', 'error')
        return redirect(url_for('checkout'))

    carrito = obtener_carrito(session['id'])
    if not carrito:
        flash('Tu carrito está vacío', 'error')
        return redirect(url_for('ver_carrito'))

    total = sum(item['subtotal'] for item in carrito)


    id_pago = crear_pago(session['id'], total, direccion)
    if not id_pago:
        flash('Error al procesar el pago ❌', 'error')
        return redirect(url_for('checkout'))

    
    for item in carrito:
        print(dict(item))
        crear_detalle_pago(id_pago, item['id_producto'], item['cantidad'], item['precio'])


    vaciar_carrito(session['id'])
    envio_factura(session['correo'],id_pago,carrito,total,direccion)

    flash('Pago realizado correctamente ✅', 'success')
    return redirect(url_for('factura', id_pago=id_pago))



@app.route('/factura/<int:id_pago>')
def factura(id_pago):
    if not session.get('id'):
        return redirect(url_for('login'))

    items = obtener_factura(id_pago)
    if not items:
        flash('Factura no encontrada', 'error')
        return redirect(url_for('tienda'))

    return render_template('factura.html', items=items, id_pago=id_pago)

def envio_factura(correo_cliente,id_pago,items,total,direccion):
    try:
        msg=Message(
            subject=f'Factura: {id_pago}',
            recipients=[correo_cliente]
        )
        
        msg.html=render_template('factura_email.html',id_pago=id_pago,items=items,total=total,direccion=direccion)
        mail.send(msg)
        
    except Exception as error:
        print(f'Error al enviar: {error}')

@app.route('/admin/dashboard')
def dashboard():
    ventas=[10,15,20]
    meses=['Enero','Febrero','Marzo']
    return render_template('dashboard.html',ventas=ventas,meses=meses)


if __name__=='__main__':
    app.run(debug=True)