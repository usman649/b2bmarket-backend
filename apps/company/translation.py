from modeltranslation.translator import TranslationOptions, translator

from apps.company.models import Company


class CompanyTranslationOptions(TranslationOptions):
    fields = ("name", "description")


translator.register(Company, CompanyTranslationOptions)
