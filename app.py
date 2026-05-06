from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
#Tabla intermedia libro_genero 
libro_genero = db.Table('libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libros.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('generos.id'), primary_key=True)
)
#Definir los modelos
class Autor(db.Model):
    __tablename__ = 'autores' 
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False) 
    nacionalidad = db.Column(db.String(100))           
    # Cascada para el requerimiento de eliminación
    libros = db.relationship('Libro', backref='autor', lazy=True, cascade="all, delete-orphan")

class Genero(db.Model):
    __tablename__ = 'generos'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)

class Libro(db.Model):
    __tablename__ = 'libros' 
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False) 
    anio = db.Column(db.Integer)
    autor_id = db.Column(db.Integer, db.ForeignKey('autores.id'), nullable=False)
    # Relación N-M vinculada a la tabla intermedia
    generos = db.relationship('Genero', secondary=libro_genero, lazy='subquery',
        backref=db.backref('libros_asociados', lazy=True))
    
#Implementar funciones
def init_db():
    """Crear la base de datos"""
    db.create_all()
    print("Base de datos creada.")

def insertar_datos():
    """Insertar mínimo 3 autores, 5 libros, 4 generos"""
    a1 = Autor(nombre="Gabriel García Márquez", nacionalidad="Colombiana")
    a2 = Autor(nombre="Isaac Asimov", nacionalidad="Estadounidense")
    a3 = Autor(nombre="Stephen Hawking", nacionalidad="Británica")
    
    g1, g2, g3, g4 = Genero(nombre="Ficción"), Genero(nombre="Ciencia"), Genero(nombre="Historia"), Genero(nombre="Tecnología")
    
    l1 = Libro(titulo="Cien Años de Soledad", anio=1967, autor=a1)
    l1.generos.extend([g1, g3])
    l2 = Libro(titulo="Fundación", anio=1951, autor=a2)
    l2.generos.extend([g1, g4])
    l3 = Libro(titulo="Yo, Robot", anio=1950, autor=a2)
    l3.generos.extend([g1, g4])
    l4 = Libro(titulo="Breve Historia del Tiempo", anio=1988, autor=a3)
    l4.generos.extend([g2, g3])
    l5 = Libro(titulo="El Amor en los Tiempos del Cólera", anio=1985, autor=a1)
    l5.generos.extend([g1])
    
    db.session.add_all([a1, a2, a3, g1, g2, g3, g4, l1, l2, l3, l4, l5])
    db.session.commit()
    print("Datos insertados (3 autores, 5 libros, 4 géneros).")

def consultar_datos():
    """Listar autores con sus libros, y generos con sus libros"""
    print("\nAUTORES Y LIBROS")
    for autor in Autor.query.all():
        print(f"Autor: {autor.nombre}")
        for libro in autor.libros: print(f"  - {libro.titulo}")
            
    print("\nGÉNEROS Y LIBROS")
    for genero in Genero.query.all():
        print(f"Género: {genero.nombre}")
        for libro in genero.libros_asociados: print(f"  - {libro.titulo}")

def actualizar_datos():
    """Actualizar el titulo de un libro"""
    libro = Libro.query.filter_by(titulo="Yo, Robot").first()
    if libro:
        libro.titulo = "Yo, Robot (Edición Especial)"
        db.session.commit()
        print(f"\nTítulo actualizado a: '{libro.titulo}'")

def eliminar_datos():
    """Eliminar un autor y sus libros en cascada"""
    autor = Autor.query.filter_by(nombre="Isaac Asimov").first()
    if autor:
        print(f"\nEliminando a {autor.nombre} y sus libros en cascada...")
        db.session.delete(autor)
        db.session.commit()
        print("Libros restantes:")
        for l in Libro.query.all(): print(f"  - {l.titulo}")

#EJECUCIÓN PRINCIPAL
if __name__ == '__main__':
    with app.app_context():
        db.drop_all() # Limpia pruebas anteriores
        init_db()
        insertar_datos()
        consultar_datos()
        actualizar_datos()
        eliminar_datos()