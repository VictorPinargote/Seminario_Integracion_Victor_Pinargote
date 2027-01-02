# tests/test_documentacion.py
ESTUDIANTE = "Victor Joel Pinargote Alvarez"


def test_raiz_devuelve_la_identidad(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"estudiante": ESTUDIANTE, "proyecto": "ShopAPI", "version": "1.0.0"}


def test_about_amplia_la_identidad(client):
    body = client.get("/about").json()
    assert body["estudiante"] == ESTUDIANTE
    assert body["asignatura"] == "Seminario de Integración"


def test_openapi_incluye_el_nombre_completo(client):
    info = client.get("/openapi.json").json()["info"]
    assert ESTUDIANTE in info["title"]
    assert ESTUDIANTE in info["description"]
    assert info["version"] == "1.0.0"


def test_todos_los_endpoints_tienen_tag_y_descripcion(client):
    openapi = client.get("/openapi.json").json()
    tags = {t["name"] for t in openapi["tags"]}
    for ruta, operaciones in openapi["paths"].items():
        for metodo, operacion in operaciones.items():
            assert set(operacion["tags"]) <= tags, (metodo, ruta)
            assert operacion.get("description"), (metodo, ruta)


def test_esquemas_principales_tienen_ejemplos(client):
    esquemas = client.get("/openapi.json").json()["components"]["schemas"]
    for nombre in ("RegisterIn", "ProductCreate", "CategoryCreate", "AddItemIn"):
        assert esquemas[nombre]["examples"]


def test_texto_mas_largo_que_la_columna_responde_422(staff_client):
    assert staff_client.post("/api/categories/", json={"name": "x" * 101}).status_code == 422
