# tests/test_products.py
import pytest

from app.infrastructure.config import settings


def _crear_categoria(staff_client, name="Hogar"):
    return staff_client.post("/api/categories/", json={"name": name}).json()


def test_create_product(staff_client):
    cat = _crear_categoria(staff_client)
    response = staff_client.post(
        "/api/products/",
        json={"name": "Lámpara", "price": "20.00", "stock": 5, "category_id": cat["id"]},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["price_with_tax"] == 23.0
    assert body["category"]["id"] == cat["id"]


def test_create_product_precio_invalido(staff_client):
    cat = _crear_categoria(staff_client)
    response = staff_client.post(
        "/api/products/", json={"name": "X", "price": "0.00", "stock": 1, "category_id": cat["id"]}
    )
    assert response.status_code == 400
    assert response.json() == {"price": ["Price must be greater than 0."]}


def test_create_product_categoria_inactiva(staff_client):
    cat = _crear_categoria(staff_client)
    staff_client.patch(f"/api/categories/{cat['id']}/", json={"is_active": False})
    response = staff_client.post(
        "/api/products/", json={"name": "X", "price": "1.00", "stock": 1, "category_id": cat["id"]}
    )
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid category_id: category does not exist or is not active."
    }


def test_available_products_solo_con_stock_y_activos(staff_client, client):
    cat = _crear_categoria(staff_client)
    staff_client.post(
        "/api/products/",
        json={"name": "Disponible", "price": "1", "stock": 3, "category_id": cat["id"]},
    )
    staff_client.post(
        "/api/products/",
        json={"name": "Agotado", "price": "1", "stock": 0, "category_id": cat["id"]},
    )
    response = client.get("/api/products/available/")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 1
    assert body["results"][0]["name"] == "Disponible"


def test_restock_product(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.post(f"/api/products/{creado['id']}/restock/", json={"quantity": 10})
    assert response.status_code == 200
    assert response.json() == {"id": creado["id"], "name": "P", "new_stock": 15}


def test_restock_cantidad_invalida(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.post(f"/api/products/{creado['id']}/restock/", json={"quantity": -3})
    assert response.status_code == 400
    assert response.json() == {"error": "Quantity must be a positive integer."}


def test_update_product_json(staff_client):
    cat = _crear_categoria(staff_client)
    creado = staff_client.post(
        "/api/products/", json={"name": "P", "price": "1", "stock": 5, "category_id": cat["id"]}
    ).json()
    response = staff_client.patch(f"/api/products/{creado['id']}/", json={"stock": 99})
    assert response.status_code == 200
    assert response.json()["stock"] == 99


def test_product_stats(staff_client):
    cat = _crear_categoria(staff_client)
    staff_client.post(
        "/api/products/", json={"name": "A", "price": "10", "stock": 0, "category_id": cat["id"]}
    )
    staff_client.post(
        "/api/products/", json={"name": "B", "price": "20", "stock": 5, "category_id": cat["id"]}
    )
    response = staff_client.get("/api/products/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total_active"] == 2
    assert body["out_of_stock"] == 1
    assert body["avg_price"] == 15.0


# ── Casos añadidos a los 8 del tutorial ─────────────────────────────────


@pytest.fixture()
def media(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "MEDIA_ROOT", tmp_path)
    return tmp_path


def _crear_producto(staff_client, **extra):
    cat = _crear_categoria(staff_client)
    datos = {"name": "P", "price": "1", "stock": 5, "category_id": cat["id"], **extra}
    return staff_client.post("/api/products/", json=datos).json()


def test_subir_imagen_guarda_el_archivo(staff_client, media):
    producto = _crear_producto(staff_client)
    response = staff_client.patch(
        f"/api/products/{producto['id']}/",
        data={"stock": "8"},
        files={"image": ("foto.html", b"contenido", "image/png")},
    )
    assert response.status_code == 200
    assert response.json()["stock"] == 8
    url = response.json()["image_url"]
    assert url.startswith("/media/products/") and url.endswith(".png")
    assert (media / url.removeprefix("/media/")).read_bytes() == b"contenido"


def test_subir_archivo_que_no_es_imagen(staff_client, media):
    producto = _crear_producto(staff_client)
    response = staff_client.patch(
        f"/api/products/{producto['id']}/", files={"image": ("a.txt", b"x", "text/plain")}
    )
    assert response.status_code == 400
    assert response.json() == {"image": ["Only JPEG, PNG, and WebP images are allowed."]}
    assert list(media.iterdir()) == []


@pytest.mark.parametrize(
    "peticion",
    [
        {"json": {"stock": "muchos"}},
        {"json": ["no", "es", "objeto"]},
        {"content": b"{roto", "headers": {"content-type": "application/json"}},
        {"data": {"stock": "muchos"}, "files": {"image": ("a.png", b"x", "image/png")}},
    ],
)
def test_patch_con_datos_mal_formados_responde_422(staff_client, media, peticion):
    producto = _crear_producto(staff_client)
    response = staff_client.patch(f"/api/products/{producto['id']}/", **peticion)
    assert response.status_code == 422


def test_patch_categoria_inexistente(staff_client):
    producto = _crear_producto(staff_client)
    response = staff_client.patch(f"/api/products/{producto['id']}/", json={"category_id": 999})
    assert response.status_code == 400


def test_eliminar_producto_y_404(staff_client):
    producto = _crear_producto(staff_client)
    ruta = f"/api/products/{producto['id']}/"
    assert staff_client.delete(ruta).status_code == 204
    assert staff_client.get(ruta).status_code == 404


def test_filtros_de_productos(staff_client):
    producto = _crear_producto(staff_client, price="50")
    filtro = {"category": producto["category"]["id"], "search": "hogar"}
    dentro = staff_client.get("/api/products/", params={**filtro, "price_min": 40})
    fuera = staff_client.get("/api/products/", params={**filtro, "price_min": 60})
    assert (dentro.json()["count"], fuera.json()["count"]) == (1, 0)


def test_no_se_elimina_una_categoria_con_productos(staff_client):
    producto = _crear_producto(staff_client)
    response = staff_client.delete(f"/api/categories/{producto['category']['id']}/")
    assert response.status_code == 400
    assert response.json() == {"error": "Cannot delete a category with products."}


def test_cliente_no_staff_no_puede_escribir(client):
    registro = client.post(
        "/api/auth/register/",
        json={
            "username": "c",
            "email": "c@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    ).json()
    headers = {"Authorization": f"Bearer {registro['access']}"}
    datos = {"name": "X", "price": "1", "category_id": 1}
    assert client.post("/api/products/", json=datos, headers=headers).status_code == 403
    assert client.get("/api/products/", headers=headers).status_code == 200
    assert client.get("/api/products/").status_code == 401
