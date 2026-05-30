from modeltranslation.translator import TranslationOptions, translator

from apps.product.models import Category, Product, Variant


class CategoryTranslationOptions(TranslationOptions):
    fields = ("name",)


translator.register(Category, CategoryTranslationOptions)


class ProductTranslationOptions(TranslationOptions):
    fields = ("name",)


translator.register(Product, ProductTranslationOptions)


class VariantTranslationOptions(TranslationOptions):
    fields = ("description",)


translator.register(Variant, VariantTranslationOptions)
