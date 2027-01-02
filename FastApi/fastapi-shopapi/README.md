# ShopAPI

**Estudiante:** Victor Joel Pinargote Alvarez  
**Asignatura:** Seminario de Integración, paralelo "A"  
**Docente:** Ing. Francisco Javier Higuera González

## 1. Descripción

ShopAPI es la API REST de una tienda en línea. Permite registrar usuarios, iniciar sesión con JWT,
administrar categorías, productos, pedidos y cuentas, subir imágenes y enviar notificaciones por correo.
Conserva el contrato de la ShopAPI original, por lo que la pueden consumir sus aplicaciones móviles.

Está organizada con Clean Architecture y aplica los principios SOLID. El detalle está en
[ARCHITECTURE.md](ARCHITECTURE.md).

| Capa | Carpeta | Responsabilidad |
|---|---|---|
| Routers | `app/presentation/api/routers/` | Reciben la petición HTTP y llaman a un caso de uso |
| Schemas | `app/presentation/api/schemas/` | Validan la entrada y la salida con Pydantic |
| Services (casos de uso) | `app/application/use_cases/` | Lógica de negocio; dependen de interfaces |
| Interfaces y entidades | `app/domain/` | Reglas del negocio y contratos de repositorios y servicios |
| Repositories | `app/infrastructure/persistence/` | Acceso a datos con SQLAlchemy |
| Dependencias | `app/presentation/api/dependencies.py` | Conecta todo mediante `Depends` |

## 2. Tecnologías

- Python 3.12 o superior, FastAPI y Uvicorn
- Pydantic y pydantic-settings
- SQLAlchemy y Alembic, con SQLite o PostgreSQL
- python-jose (JWT) y passlib con bcrypt
- pytest
- Docker y Docker Compose (opcional)

## 3. Instalación y ejecución desde cero

```bash
git clone https://github.com/VictorPinargote/Seminario_Integracion_Victor_Pinargote.git
cd Seminario_Integracion_Victor_Pinargote/FastApi/fastapi-shopapi

# Entorno virtual (en Windows: .venv\Scripts\activate)
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Configuración
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"   # pega el resultado en SECRET_KEY, dentro de .env

# Crear las tablas e iniciar la API
alembic upgrade head
uvicorn app.main:app --reload
```

| Dirección | Contenido |
|---|---|
| <http://127.0.0.1:8000/> | Nombre del estudiante, proyecto y versión |
| <http://127.0.0.1:8000/about> | Datos ampliados del proyecto |
| <http://127.0.0.1:8000/docs> | Documentación interactiva (Swagger UI) |
| <http://127.0.0.1:8000/redoc> | Documentación de lectura (ReDoc) |

### Crear la primera cuenta de staff

Registra una cuenta en `POST /api/auth/register/` y dale el rol desde la terminal. Las siguientes ya se
pueden promover con `PATCH /api/users/{id}/`.

```bash
python -c "
from app.infrastructure.db.database import SessionLocal
from app.infrastructure.db.models import UserModel
db = SessionLocal()
db.query(UserModel).filter_by(username='admin').update({'is_staff': True})
db.commit()"
```

### Con Docker y PostgreSQL

Define también `POSTGRES_PASSWORD` en `.env` y ejecuta:

```bash
docker compose up -d --build
docker compose exec api uv run alembic upgrade head
```

## 4. Pruebas

```bash
pytest tests/ -q
```

La suite tiene 112 pruebas de dominio, repositorios, endpoints y contrato. Usan una base SQLite en memoria.

## 5. Checkpoints

Cada checkpoint se desarrolló en su propia rama.

| N.º | Contenido | Rama |
|---|---|---|
| 1 | Estructura base y endpoint de salud | `FASTAPI-SHOPAPI-01-BASE` |
| 2 | Conexión a la base de datos | `FASTAPI-SHOPAPI-02-CONEXION-BASE-DE-DATOS` |
| 3 | Entidades del dominio | `FASTAPI-SHOPAPI-03-ENTITIES` |
| 4 | Interfaces de repositorios y servicios | `FASTAPI-SHOPAPI-04-INTERFACES` |
| 5 | Modelos SQLAlchemy y repositorios | `FASTAPI-SHOPAPI-05-MODELOS-SQLALCHEMY` |
| 6 | Registro e inicio de sesión con JWT | `FASTAPI-SHOPAPI-06-REGISTER-LOGIN` |
| 7 | Renovación de token y usuario actual | `FASTAPI-SHOPAPI-07-REFRESH-TOKEN` |
| 8 | Recuperación de contraseña | `FASTAPI-SHOPAPI-08-PASSWORD-RESET` |
| 9 | CRUD de categorías y paginación | `FASTAPI-SHOPAPI-09-CATEGORIAS` |
| 10 | Productos, filtros, stock e imágenes | `FASTAPI-SHOPAPI-10-PRODUCTOS` |
| 11 | Pedidos: crear, agregar productos y confirmar | `FASTAPI-SHOPAPI-11-PEDIDOS` |
| 12 | Administración de pedidos | `FASTAPI-SHOPAPI-12-ADMINISTRACION-PEDIDOS` |
| 13 | Perfil, contraseña y avatar | `FASTAPI-SHOPAPI-13-PERFIL-USUARIO` |
| 14 | Administración de usuarios | `FASTAPI-SHOPAPI-14-ADMINISTRACION-USUARIOS` |
| 15 | Notificaciones por correo | `FASTAPI-SHOPAPI-15-EMAILS` |
| 16 | Prueba de contrato de extremo a extremo | `FASTAPI-SHOPAPI-16-PRUEBA-CONTRATO` |
| 17 | Alembic y Docker Compose | `FASTAPI-SHOPAPI-17-ALEMBIC-DOCKER` |
| 18 | Documento de arquitectura | `FASTAPI-SHOPAPI-18-ARQUITECTURA` |
| Cierre | OpenAPI personalizado y documentación | `FASTAPI-SHOPAPI-19-CIERRE-DOCUMENTACION` |

## 6. Tutorial de referencia

[ShopAPI en FastAPI](https://francisco-higuera.site/tutorials/shopapi-en-fastapi)
