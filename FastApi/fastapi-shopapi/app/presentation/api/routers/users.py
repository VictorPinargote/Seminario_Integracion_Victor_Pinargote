# app/presentation/api/routers/users.py
from fastapi import APIRouter, Depends, Request

from app.application.use_cases.users.change_password import ChangePasswordUseCase
from app.application.use_cases.users.create_user import CreateUserUseCase
from app.application.use_cases.users.delete_user import DeleteUserUseCase
from app.application.use_cases.users.get_profile import GetProfileUseCase
from app.application.use_cases.users.get_user import GetUserUseCase
from app.application.use_cases.users.get_user_stats import GetUserStatsUseCase
from app.application.use_cases.users.list_users import ListUsersUseCase
from app.application.use_cases.users.replace_user import ReplaceUserUseCase
from app.application.use_cases.users.toggle_user_active import ToggleUserActiveUseCase
from app.application.use_cases.users.update_profile import UpdateProfileUseCase
from app.application.use_cases.users.update_user import UpdateUserUseCase
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserFilters
from app.presentation.api import metadata
from app.presentation.api.dependencies import (
    get_change_password_use_case,
    get_create_user_use_case,
    get_current_user,
    get_delete_user_use_case,
    get_get_user_use_case,
    get_list_users_use_case,
    get_profile_use_case,
    get_replace_user_use_case,
    get_toggle_user_active_use_case,
    get_update_profile_use_case,
    get_update_user_use_case,
    get_user_stats_use_case,
    require_staff_user,
)
from app.presentation.api.mappers import user_view_to_admin_out, user_view_to_profile_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.request_parsing import documentar_cuerpo, leer_cambios
from app.presentation.api.schemas.users import (
    ChangePasswordIn,
    UserAdminCreate,
    UserAdminOut,
    UserAdminPut,
    UserAdminUpdate,
    UserProfileOut,
    UserProfileUpdate,
    UserStatsOut,
)

router = APIRouter(prefix="/users", tags=[metadata.USUARIOS])


@router.get("/profile/", summary="Ver mi perfil", response_model=UserProfileOut)
def get_profile(
    usuario: User = Depends(get_current_user),
    use_case: GetProfileUseCase = Depends(get_profile_use_case),
) -> UserProfileOut:
    """Datos de la cuenta y cantidad de pedidos."""
    return user_view_to_profile_out(use_case.execute(usuario))


@router.patch(
    "/profile/",
    summary="Editar mi perfil o avatar",
    response_model=UserProfileOut,
    openapi_extra=documentar_cuerpo(UserProfileUpdate, "avatar"),
)
async def update_profile(
    request: Request,
    usuario: User = Depends(get_current_user),
    use_case: UpdateProfileUseCase = Depends(get_update_profile_use_case),
) -> UserProfileOut:
    """Acepta JSON o `multipart/form-data` con el avatar."""
    changes, avatar = await leer_cambios(request, UserProfileUpdate, "avatar")
    vista = use_case.execute(usuario, changes, avatar)
    return user_view_to_profile_out(vista)


@router.post("/change-password/", summary="Cambiar mi contraseña", response_model=None)
def change_password(
    payload: ChangePasswordIn,
    usuario: User = Depends(get_current_user),
    use_case: ChangePasswordUseCase = Depends(get_change_password_use_case),
) -> dict:
    """Exige la contraseña actual."""
    mensaje = use_case.execute(
        usuario, payload.current_password, payload.new_password, payload.new_password2
    )
    return {"message": mensaje}


@router.get("/stats/", summary="Estadísticas de usuarios", response_model=UserStatsOut)
def user_stats(
    _staff: User = Depends(require_staff_user),
    use_case: GetUserStatsUseCase = Depends(get_user_stats_use_case),
) -> UserStatsOut:
    """Solo staff. Cuentas activas, inactivas y de staff."""
    stats = use_case.execute()
    return UserStatsOut(
        total=stats.total, active=stats.active, inactive=stats.inactive, staff=stats.staff
    )


@router.get("/", summary="Listar usuarios")
def list_users(
    request: Request,
    params: PageParams = Depends(),
    is_staff: bool | None = None,
    is_active: bool | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _staff: User = Depends(require_staff_user),
    use_case: ListUsersUseCase = Depends(get_list_users_use_case),
) -> dict:
    """Solo staff. Lista paginada con búsqueda y filtros."""
    filtros = UserFilters(search=search, is_staff=is_staff, is_active=is_active, ordering=ordering)
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, user_view_to_admin_out)


@router.post("/", summary="Crear un usuario", response_model=UserAdminOut, status_code=201)
def create_user(
    payload: UserAdminCreate,
    _staff: User = Depends(require_staff_user),
    use_case: CreateUserUseCase = Depends(get_create_user_use_case),
) -> UserAdminOut:
    """Solo staff. Puede crear cuentas de staff."""
    vista = use_case.execute(
        payload.username,
        payload.email,
        payload.password,
        payload.first_name,
        payload.last_name,
        payload.is_staff,
        payload.is_active,
    )
    return user_view_to_admin_out(vista)


@router.get("/{user_id}/", summary="Ver un usuario", response_model=UserAdminOut)
def get_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: GetUserUseCase = Depends(get_get_user_use_case),
) -> UserAdminOut:
    """Solo staff."""
    return user_view_to_admin_out(use_case.execute(user_id))


@router.patch("/{user_id}/", summary="Editar un usuario", response_model=UserAdminOut)
def update_user(
    user_id: int,
    payload: UserAdminUpdate,
    _staff: User = Depends(require_staff_user),
    use_case: UpdateUserUseCase = Depends(get_update_user_use_case),
) -> UserAdminOut:
    """Solo staff. Permite dar o quitar el rol de staff."""
    cambios = payload.model_dump(exclude_unset=True, exclude_none=True)
    return user_view_to_admin_out(use_case.execute(user_id, cambios))


@router.put("/{user_id}/", summary="Reemplazar un usuario", response_model=UserAdminOut)
def replace_user(
    user_id: int,
    payload: UserAdminPut,
    _staff: User = Depends(require_staff_user),
    use_case: ReplaceUserUseCase = Depends(get_replace_user_use_case),
) -> UserAdminOut:
    """Solo staff. Exige todos los campos."""
    vista = use_case.execute(
        user_id,
        payload.email,
        payload.first_name,
        payload.last_name,
        payload.is_staff,
        payload.is_active,
    )
    return user_view_to_admin_out(vista)


@router.delete("/{user_id}/", summary="Eliminar un usuario", status_code=204)
def delete_user(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: DeleteUserUseCase = Depends(get_delete_user_use_case),
) -> None:
    """Solo staff. Elimina también sus pedidos."""
    use_case.execute(user_id)


@router.post("/{user_id}/toggle-active/", summary="Activar o desactivar una cuenta")
def toggle_active(
    user_id: int,
    _staff: User = Depends(require_staff_user),
    use_case: ToggleUserActiveUseCase = Depends(get_toggle_user_active_use_case),
) -> dict:
    """Solo staff. Invierte el estado actual."""
    mensaje, is_active = use_case.execute(user_id)
    return {"message": mensaje, "is_active": is_active}
