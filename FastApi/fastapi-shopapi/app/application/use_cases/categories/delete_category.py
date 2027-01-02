# app/application/use_cases/categories/delete_category.py
from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductFilters, ProductRepository


class DeleteCategoryUseCase:
    def __init__(self, categories: CategoryRepository, products: ProductRepository) -> None:
        self.categories = categories
        self.products = products

    def execute(self, category_id: int) -> None:
        categoria = self.categories.get_by_id(category_id)
        if categoria is None:
            raise NotFoundError("Not found.")
        if self.products.list(ProductFilters(category_id=category_id), 1, 1).total:
            raise SimpleError("Cannot delete a category with products.")
        self.categories.delete(categoria)
