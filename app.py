from flask import Flask
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Configuración de la base de datos
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///biblioteca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 1. REQUERIMIENTO: Tabla intermedia para relación N-M (Libro <-> Genero).
libro_genero = db.Table('libro_genero',
    db.Column('libro_id', db.Integer, db.ForeignKey('libro.id'), primary_key=True),
    db.Column('genero_id', db.Integer, db.ForeignKey('genero.id'), primary_key=True)
)

# 2. REQUERIMIENTO: Definir los modelos con relaciones
class Autor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    nacionalidad = db.Column(db.String(50))
    # Relación 1-N: Un autor tiene muchos libros. 
    # cascade="all, delete-orphan" cumple el requerimiento de eliminación en cascada.
    libros = db.relationship('Libro', backref='autor', cascade="all, delete-orphan", lazy=True)

class Libro(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer)
    autor_id = db.Column(db.Integer, db.ForeignKey('autor.id'), nullable=False)
    # Relación N-M con Genero usando la tabla intermedia
    generos = db.relationship('Genero', secondary=libro_genero, backref='libros', lazy='subquery')

class Genero(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False, unique=True)

# --- FUNCIONES REQUERIDAS ---

# A. init_db() — crear la base de datos
def init_db():
    with app.app_context():
        db.create_all()
        print("✅ Base de datos creada.")

# B. insertar_datos() — mínimo 3 autores, 5 libros, 4 géneros
def insertar_datos():
    with app.app_context():
        # Crear Géneros
        g1 = Genero(nombre="Ficción")
        g2 = Genero(nombre="Ciencia")
        g3 = Genero(nombre="Historia")
        g4 = Genero(nombre="Tecnología")

        # Crear Autores
        a1 = Autor(nombre="Gabriel García Márquez", nacionalidad="Colombiano")
        a2 = Autor(nombre="Isaac Asimov", nacionalidad="Ruso-Estadounidense")
        a3 = Autor(nombre="Marie Curie", nacionalidad="Polaca")

        # Crear Libros y asociar autores y géneros
        l1 = Libro(titulo="Cien años de soledad", anio=1967, autor=a1, generos=[g1, g3])
        l2 = Libro(titulo="El amor en los tiempos del cólera", anio=1985, autor=a1, generos=[g1])
        l3 = Libro(titulo="Fundación", anio=1951, autor=a2, generos=[g1, g2])
        l4 = Libro(titulo="Breve historia de la química", anio=1965, autor=a2, generos=[g2, g3])
        l5 = Libro(titulo="Investigaciones sobre sustancias radiactivas", anio=1903, autor=a3, generos=[g2, g4])

        db.session.add_all([a1, a2, a3, g1, g2, g3, g4, l1, l2, l3, l4, l5])
        db.session.commit()
        print("✅ Datos iniciales insertados.")

# C. consultar_datos() — listar autores/libros y géneros/libros
def consultar_datos():
    with app.app_context():
        print("\n--- AUTORES Y SUS LIBROS ---")
        autores = Autor.query.all()
        for a in autores:
            titulos = [l.titulo for l in a.libros]
            print(f"Autor: {a.nombre} | Libros: {', '.join(titulos)}")

        print("\n--- GÉNEROS Y SUS LIBROS ---")
        generos = Genero.query.all()
        for g in generos:
            titulos = [l.titulo for l in g.libros]
            print(f"Género: {g.nombre} | Libros: {', '.join(titulos)}")

# D. actualizar_datos() — actualizar el título de un libro
def actualizar_datos():
    with app.app_context():
        libro = Libro.query.filter_by(titulo="Fundación").first()
        if libro:
            libro.titulo = "Fundación (Edición Especial)"
            db.session.commit()
            print(f"\n✅ Libro actualizado: {libro.titulo}")

# E. eliminar_datos() — eliminar un autor (y sus libros en cascada)
def eliminar_datos():
    with app.app_context():
        autor = Autor.query.filter_by(nombre="Gabriel García Márquez").first()
        if autor:
            db.session.delete(autor)
            db.session.commit()
            print(f"\n✅ Autor '{autor.nombre}' y sus libros eliminados en cascada.")

if __name__ == "__main__":
    init_db()
    insertar_datos()
    consultar_datos()
    actualizar_datos()
    eliminar_datos()
    # Volver a consultar para ver que el autor y sus libros ya no existen
    print("\n--- VERIFICACIÓN TRAS ELIMINACIÓN ---")
    consultar_datos()