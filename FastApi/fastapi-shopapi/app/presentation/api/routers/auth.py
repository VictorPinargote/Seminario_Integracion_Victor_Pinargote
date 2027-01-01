# app/presentation/api/routers/auth.py
from fastapi import APIRouter, Depends, status

from app.application.use_cases.auth.confirm_password_reset import ConfirmPasswordResetUseCase
from app.application.use_cases.auth.login import LoginUseCase
from app.application.use_cases.auth.logout import LogoutUseCase
from app.application.use_cases.auth.refresh_token import RefreshTokenUseCase
from app.application.use_cases.auth.register_user import RegisterUserUseCase
from app.application.use_cases.auth.request_password_reset import RequestPasswordResetUseCase
from app.application.use_cases.auth.verify_token import VerifyTokenUseCase
from app.domain.entities.user import User
from app.presentation.api import metadata
from app.presentation.api.dependencies import (
    get_confirm_password_reset_use_case,
    get_current_user,
    get_login_use_case,
    get_logout_use_case,
    get_refresh_token_use_case,
    get_register_use_case,
    get_request_password_reset_use_case,
    get_verify_token_use_case,
)
from app.presentation.api.schemas.auth import (
    LoginIn,
    LogoutIn,
    RegisterIn,
    TokenRefreshIn,
    TokenRefreshOut,
    TokenResponse,
    TokenVerifyIn,
)
from app.presentation.api.schemas.password_reset import (
    PasswordResetConfirmIn,
    PasswordResetRequestIn,
)
from app.presentation.api.schemas.user import UserOut

router = APIRouter(prefix="/auth", tags=[metadata.AUTENTICACION])


def _to_token_response(resultado) -> TokenResponse:
    return TokenResponse(
        access=resultado.access,
        refresh=resultado.refresh,
        user_id=resultado.user.id,
        username=resultado.user.username,
        email=resultado.user.email,
        is_staff=resultado.user.is_staff,
    )


@router.post(
    "/register/",
    summary="Registrar una cuenta",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterIn,
    use_case: RegisterUserUseCase = Depends(get_register_use_case),
) -> TokenResponse:
    """Crea un cliente y devuelve sus tokens de acceso y de renovación."""
    resultado = use_case.execute(
        payload.username, payload.email, payload.password, payload.password2
    )
    return _to_token_response(resultado)


@router.post("/login/", summary="Iniciar sesión", response_model=TokenResponse)
def login(
    payload: LoginIn,
    use_case: LoginUseCase = Depends(get_login_use_case),
) -> TokenResponse:
    """Valida usuario y contraseña y devuelve los tokens."""
    resultado = use_case.execute(payload.username, payload.password)
    return _to_token_response(resultado)


@router.get("/me/", summary="Usuario autenticado", response_model=UserOut)
def me(usuario: User = Depends(get_current_user)) -> User:
    """Devuelve los datos de la cuenta dueña del token."""
    return usuario


@router.post("/token/refresh/", summary="Renovar el token", response_model=TokenRefreshOut)
def refresh_token(
    payload: TokenRefreshIn,
    use_case: RefreshTokenUseCase = Depends(get_refresh_token_use_case),
) -> TokenRefreshOut:
    """Entrega tokens nuevos e invalida el de renovación usado."""
    resultado = use_case.execute(payload.refresh)
    return TokenRefreshOut(access=resultado.access, refresh=resultado.refresh)


@router.post("/token/verify/", summary="Verificar un token", status_code=status.HTTP_200_OK)
def verify_token(
    payload: TokenVerifyIn,
    use_case: VerifyTokenUseCase = Depends(get_verify_token_use_case),
) -> dict:
    """Responde 200 si el token es válido y 401 si no lo es."""
    use_case.execute(payload.token)
    return {}


@router.post("/logout/", summary="Cerrar sesión", response_model=None)
def logout(
    payload: LogoutIn,
    usuario: User = Depends(get_current_user),
    use_case: LogoutUseCase = Depends(get_logout_use_case),
) -> dict:
    """Invalida el token de renovación."""
    mensaje = use_case.execute(payload.refresh)
    return {"message": mensaje}


@router.post(
    "/password-reset/",
    summary="Solicitar recuperación de contraseña",
    status_code=status.HTTP_200_OK,
)
def password_reset_request(
    payload: PasswordResetRequestIn,
    use_case: RequestPasswordResetUseCase = Depends(get_request_password_reset_use_case),
) -> dict:
    """Inicia la recuperación para el correo indicado."""
    return use_case.execute(payload.email)


@router.post(
    "/password-reset/confirm/", summary="Confirmar nueva contraseña", status_code=status.HTTP_200_OK
)
def password_reset_confirm(
    payload: PasswordResetConfirmIn,
    use_case: ConfirmPasswordResetUseCase = Depends(get_confirm_password_reset_use_case),
) -> dict:
    """Cambia la contraseña con el código recibido, de un solo uso."""
    return use_case.execute(payload.uid, payload.token, payload.new_password, payload.new_password2)
