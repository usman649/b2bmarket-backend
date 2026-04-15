from modeltranslation.translator import TranslationOptions, translator

from apps.product.models import Category, Product


class CategoryTranslationOptions(TranslationOptions):
    fields = ("name",)


translator.register(Category, CategoryTranslationOptions)


class ProductTranslationOptions(TranslationOptions):
    fields = ("name", "description")


translator.register(Product, ProductTranslationOptions)
