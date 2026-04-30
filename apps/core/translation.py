from modeltranslation.translator import TranslationOptions, translator

from apps.core.models import Faq


class FaqTranslationOptions(TranslationOptions):
    fields = ("name", "description")


translator.register(Faq, FaqTranslationOptions)