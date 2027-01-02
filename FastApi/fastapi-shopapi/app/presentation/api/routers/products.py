# app/presentation/api/routers/products.py
from decimal import Decimal

from fastapi import APIRouter, Depends, Request

from app.application.use_cases.products.create_product import CreateProductUseCase
from app.application.use_cases.products.delete_product import DeleteProductUseCase
from app.application.use_cases.products.get_product import GetProductUseCase
from app.application.use_cases.products.get_product_stats import GetProductStatsUseCase
from app.application.use_cases.products.list_products import (
    ListAvailableProductsUseCase,
    ListProductsUseCase,
)
from app.application.use_cases.products.replace_product import ReplaceProductUseCase
from app.application.use_cases.products.restock_product import RestockProductUseCase
from app.application.use_cases.products.update_product import UpdateProductUseCase
from app.domain.entities.user import User
from app.domain.repositories.product_repository import ProductFilters
from app.presentation.api import metadata
from app.presentation.api.dependencies import (
    get_create_product_use_case,
    get_current_user,
    get_delete_product_use_case,
    get_get_product_use_case,
    get_list_available_products_use_case,
    get_list_products_use_case,
    get_product_stats_use_case,
    get_replace_product_use_case,
    get_restock_product_use_case,
    get_update_product_use_case,
    require_staff_user,
    staff_write_or_read,
)
from app.presentation.api.mappers import product_view_to_out
from app.presentation.api.pagination import PageParams, paginated_response
from app.presentation.api.request_parsing import documentar_cuerpo, leer_cambios
from app.presentation.api.schemas.products import (
    ProductCreate,
    ProductOut,
    ProductPut,
    ProductStatsOut,
    ProductUpdate,
)

router = APIRouter(prefix="/products", tags=[metadata.PRODUCTOS])


@router.get("/available/", summary="Catálogo público")
def available_products(
    request: Request,
    params: PageParams = Depends(),
    use_case: ListAvailableProductsUseCase = Depends(get_list_available_products_use_case),
) -> dict:
    """No requiere sesión. Muestra productos activos con stock."""
    pagina = use_case.execute(params.page, params.page_size)
    return paginated_response(pagina, params, request, product_view_to_out)


@router.get("/stats/", summary="Estadísticas de productos", response_model=ProductStatsOut)
def product_stats(
    _usuario: User = Depends(get_current_user),
    use_case: GetProductStatsUseCase = Depends(get_product_stats_use_case),
) -> ProductStatsOut:
    """Totales, precios y stock del catálogo."""
    stats = use_case.execute()
    return ProductStatsOut(
        total_active=stats.total_active,
        total_inactive=stats.total_inactive,
        out_of_stock=stats.out_of_stock,
        avg_price=stats.avg_price,
        max_price=stats.max_price,
        min_price=stats.min_price,
        total_stock=stats.total_stock,
    )


@router.get("/", summary="Listar productos")
def list_products(
    request: Request,
    params: PageParams = Depends(),
    name: str | None = None,
    price_min: Decimal | None = None,
    price_max: Decimal | None = None,
    stock_min: int | None = None,
    stock_max: int | None = None,
    category_name: str | None = None,
    is_active: bool | None = None,
    category: int | None = None,
    search: str | None = None,
    ordering: str | None = None,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ListProductsUseCase = Depends(get_list_products_use_case),
) -> dict:
    """Lista paginada con filtros por precio, stock, categoría y estado."""
    filtros = ProductFilters(
        name=name,
        price_min=price_min,
        price_max=price_max,
        stock_min=stock_min,
        stock_max=stock_max,
        category_id=category,
        category_name=category_name,
        is_active=is_active,
        search=search,
        ordering=ordering,
    )
    pagina = use_case.execute(filtros, params.page, params.page_size)
    return paginated_response(pagina, params, request, product_view_to_out)


@router.post("/", summary="Crear un producto", response_model=ProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    _usuario: User = Depends(staff_write_or_read),
    use_case: CreateProductUseCase = Depends(get_create_product_use_case),
) -> ProductOut:
    """Solo staff. El precio debe ser mayor que 0 y la categoría, activa."""
    vista = use_case.execute(
        payload.name,
        payload.description,
        payload.price,
        payload.stock,
        payload.is_active,
        payload.category_id,
    )
    return product_view_to_out(vista)


@router.get("/{product_id}/", summary="Ver un producto", response_model=ProductOut)
def get_product(
    product_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: GetProductUseCase = Depends(get_get_product_use_case),
) -> ProductOut:
    """Incluye el precio con IVA del 15 % y su categoría."""
    return product_view_to_out(use_case.execute(product_id))


@router.patch(
    "/{product_id}/",
    summary="Editar un producto o subir su imagen",
    response_model=ProductOut,
    openapi_extra=documentar_cuerpo(ProductUpdate, "image"),
)
async def update_product(
    product_id: int,
    request: Request,
    _usuario: User = Depends(require_staff_user),
    use_case: UpdateProductUseCase = Depends(get_update_product_use_case),
) -> ProductOut:
    """Solo staff. Acepta JSON o `multipart/form-data`.

    La imagen puede ser JPEG, PNG o WebP de hasta 2 MB.
    """
    changes, image = await leer_cambios(request, ProductUpdate, "image")
    vista = use_case.execute(product_id, changes, image)
    return product_view_to_out(vista)


@router.post("/{product_id}/restock/", summary="Reabastecer stock")
def restock_product(
    product_id: int,
    payload: dict,
    _usuario: User = Depends(require_staff_user),
    use_case: RestockProductUseCase = Depends(get_restock_product_use_case),
) -> dict:
    """Solo staff. Suma `quantity` al stock actual."""
    product_id_result, name, new_stock = use_case.execute(product_id, payload.get("quantity", 0))
    return {"id": product_id_result, "name": name, "new_stock": new_stock}


@router.put("/{product_id}/", summary="Reemplazar un producto", response_model=ProductOut)
def replace_product(
    product_id: int,
    payload: ProductPut,
    _usuario: User = Depends(staff_write_or_read),
    use_case: ReplaceProductUseCase = Depends(get_replace_product_use_case),
) -> ProductOut:
    """Solo staff. Exige todos los campos."""
    vista = use_case.execute(
        product_id,
        payload.name,
        payload.description,
        payload.price,
        payload.stock,
        payload.is_active,
        payload.category_id,
    )
    return product_view_to_out(vista)


@router.delete("/{product_id}/", summary="Eliminar un producto", status_code=204)
def delete_product(
    product_id: int,
    _usuario: User = Depends(staff_write_or_read),
    use_case: DeleteProductUseCase = Depends(get_delete_product_use_case),
) -> None:
    """Solo staff. No se permite si aparece en algún pedido."""
    use_case.execute(product_id)
