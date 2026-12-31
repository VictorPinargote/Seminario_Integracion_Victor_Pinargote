# app/application/use_cases/products/delete_product.py
from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.product_repository import ProductRepository


class DeleteProductUseCase:
    def __init__(self, products: ProductRepository, orders: OrderRepository) -> None:
        self.products = products
        self.orders = orders

    def execute(self, product_id: int) -> None:
        producto = self.products.get_by_id(product_id)
        if producto is None:
            raise NotFoundError("Not found.")
        if self.orders.exists_with_product(product_id):
            raise SimpleError("Cannot delete a product that belongs to an order.")
        self.products.delete(producto)
