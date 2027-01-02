# tests/test_users_admin.py
def test_create_user_como_staff(staff_client):
    response = staff_client.post(
        "/api/users/",
        json={
            "username": "nuevo",
            "email": "nuevo@test.com",
            "password": "clave12345",
            "is_staff": True,
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["is_staff"] is True
    assert body["num_orders"] == 0


def test_create_user_username_duplicado(staff_client):
    staff_client.post(
        "/api/users/", json={"username": "dup", "email": "dup@test.com", "password": "clave12345"}
    )
    response = staff_client.post(
        "/api/users/", json={"username": "dup", "email": "otro@test.com", "password": "clave12345"}
    )
    assert response.status_code == 400
    assert response.json() == {"detail": "This username is already taken."}


def test_list_users_requiere_staff(client):
    response = client.get("/api/users/")
    assert response.status_code in (401, 403)


def test_list_users_como_staff(staff_client):
    staff_client.post(
        "/api/users/", json={"username": "a", "email": "a@test.com", "password": "clave12345"}
    )
    response = staff_client.get("/api/users/")
    assert response.status_code == 200
    assert response.json()["count"] >= 2  # admin + a


def test_update_user_patch(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "b", "email": "b@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.patch(f"/api/users/{creado['id']}/", json={"is_staff": True})
    assert response.status_code == 200
    assert response.json()["is_staff"] is True


def test_toggle_active(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "c", "email": "c@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.post(f"/api/users/{creado['id']}/toggle-active/")
    assert response.status_code == 200
    assert response.json() == {"message": "User deactivated.", "is_active": False}


def test_delete_user(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "d", "email": "d@test.com", "password": "clave12345"}
    ).json()
    response = staff_client.delete(f"/api/users/{creado['id']}/")
    assert response.status_code == 204
    assert staff_client.get(f"/api/users/{creado['id']}/").status_code == 404


def test_user_stats(staff_client):
    staff_client.post(
        "/api/users/",
        json={"username": "e", "email": "e@test.com", "password": "clave12345", "is_staff": True},
    )
    response = staff_client.get("/api/users/stats/")
    assert response.status_code == 200
    body = response.json()
    assert body["total"] >= 2
    assert body["staff"] >= 2


def test_eliminar_usuario_elimina_sus_pedidos(staff_client, client):
    registro = client.post(
        "/api/auth/register/",
        json={
            "username": "f",
            "email": "f@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    ).json()
    client.post("/api/orders/", headers={"Authorization": f"Bearer {registro['access']}"})
    assert staff_client.get("/api/orders/").json()["count"] == 1
    assert staff_client.delete(f"/api/users/{registro['user_id']}/").status_code == 204
    assert staff_client.get("/api/orders/").json()["count"] == 0


def test_put_usuario_y_email_duplicado(staff_client):
    creado = staff_client.post(
        "/api/users/", json={"username": "g", "email": "g@test.com", "password": "clave12345"}
    ).json()
    datos = {
        "email": "g2@test.com",
        "first_name": "G",
        "last_name": "H",
        "is_staff": False,
        "is_active": True,
    }
    ruta = f"/api/users/{creado['id']}/"
    assert staff_client.put(ruta, json=datos).json()["email"] == "g2@test.com"
    repetido = staff_client.patch(ruta, json={"email": "admin@test.com"})
    assert repetido.status_code == 400
    assert repetido.json() == {"detail": "This email is already in use."}


def test_cliente_normal_recibe_403(client):
    registro = client.post(
        "/api/auth/register/",
        json={
            "username": "h",
            "email": "h@test.com",
            "password": "clave12345",
            "password2": "clave12345",
        },
    ).json()
    headers = {"Authorization": f"Bearer {registro['access']}"}
    for ruta in ("/api/users/", "/api/users/stats/", f"/api/users/{registro['user_id']}/"):
        assert client.get(ruta, headers=headers).status_code == 403
