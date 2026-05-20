👟 Stock Zapatillas - Sistema de Gestión de Inventario

Sistema de gestión de stock desarrollado en Python para administrar productos (zapatillas), incluyendo control de marcas, modelos, colores, talles y cantidades disponibles.

📌 Descripción

Este proyecto permite llevar un control básico de inventario para un negocio de zapatillas, facilitando:

  Alta de productos
  Gestión de stock por modelo y variantes
  Registro de marcas, colores y talles
  Consulta de inventario
  Persistencia de datos mediante base de datos SQLite
🧰 Tecnologías utilizadas
  Python 3
  SQLite3
  (Opcional) Flask / API si lo expandís a futuro
  Git & GitHub para control de versiones
📁 Estructura del proyecto (sugerida)
Proyecto stock-zapatillas/
│
├── main.py
├── database/
│   └── db.sqlite
├── models/
├── services/
├── utils/
├── requirements.txt
└── README.md
🚀 Instalación y uso
  1. Clonar el repositorio
git clone https://github.com/TU_USUARIO/stock-zapatillas.git
  2. Entrar al proyecto
cd stock-zapatillas
  3. Crear entorno virtual (opcional pero recomendado)
python -m venv venv

Activar:

Windows:

venv\Scripts\activate
  4. Instalar dependencias
pip install -r requirements.txt
  5. Ejecutar el programa
python main.py
⚙️ Funcionalidades principales
  📦 Gestión de productos
  👟 Control de modelos de zapatillas
  🎨 Variantes por color
  📏 Control de talles
  📊 Seguimiento de stock disponible
  💾 Base de datos local SQLite
  📌 Futuras mejoras
  Interfaz gráfica (Tkinter o web)
  Login de usuarios (admin / vendedor)
  API REST con Flask o FastAPI
  Dashboard con estadísticas de ventas
  Sistema de ventas y facturación
  👨‍💻 Autor

Desarrollado por Fernando Blanco

Proyecto personal de aprendizaje y portfolio en programación Python.

📄 Licencia

Uso libre para fines educativos y de aprendizaje.
