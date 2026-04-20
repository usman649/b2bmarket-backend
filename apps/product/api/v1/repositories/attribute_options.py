# from apps.core.exceptions import ObjectNotFoundException
# from apps.product.models import AttributeValue


# class AttributeOptionRepository:
#     def get_attribute_options(self):
#         attribute_option = AttributeValue.objects.all()
#         return attribute_option

#     def get_attribute_option(self, attribute_id):
#         attribute_option = AttributeValue.objects.filter(id=attribute_id).first()
#         if not attribute_option:
#             raise ObjectNotFoundException(
#                 message="Attribute Option not found",
#                 message_key="attribute_option_not_found",
#             )
#         return attribute_option
