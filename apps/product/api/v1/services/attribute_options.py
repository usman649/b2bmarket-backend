# from rest_framework import status

# from apps.core.services import BaseService
# from apps.product.api.v1.repositories.attribute_options import (
#     AttributeOptionRepository
# )
# from apps.product.api.v1.serializers.attribute_options import (
#     AttributeOptionCreateUpdateSerializer,
#     AttributeOptionListSerializer,
# )


# class AttributeOptionService(BaseService):
#     def __init__(self, request):
#         super().__init__(request)
#         self.db = AttributeOptionRepository()

#     def get_attribute_options(self, *args, **kwargs):
#         attributes_options = self.db.get_attribute_options()
#         return self.get_response(
#             attributes_options,
#             AttributeOptionListSerializer,
#             context={"request": self.request},
#             many=True,
#         )

#     def create_attribute_option(self, *args, **kwargs):
#         serializer = AttributeOptionCreateUpdateSerializer(
#             data=self.request.data, context={"request": self.request}
#         )
#         serializer.is_valid(raise_exception=True)
#         attribute_options = serializer.save()
#         return self.get_response_object(
#             attribute_options,
#             AttributeOptionListSerializer,
#             context={"request": self.request},
#         )

#     def delete_attribute_option(self, *args, **kwargs):
#         attribute_option = self.db.get_attribute_option(attribute_id=kwargs.get("id"))
#         attribute_option.delete()
#         return self.get_response_object(
#             context={"request": self.request},
#             status_code=status.HTTP_204_NO_CONTENT,
#         )

#     def get_attribute_option(self, *args, **kwargs):
#         attribute_option = self.db.get_attribute_option(attribute_id=kwargs.get("id"))
#         return self.get_response_object(
#             attribute_option,
#             AttributeOptionListSerializer,
#             context={"request": self.request},
#         )

#     def update_attribute_option(self, *args, **kwargs):
#         attribute_option = self.db.get_attribute_option(attribute_id=kwargs.get("id"))
#         serializer = AttributeOptionCreateUpdateSerializer(
#             data=self.request.data,
#             context={"request": self.request},
#             partial=True,
#             instance=attribute_option,
#         )
#         serializer.is_valid(raise_exception=True)
#         new_attribute_option = serializer.save()
#         return self.get_response_object(
#             new_attribute_option,
#             AttributeOptionListSerializer,
#             context={"request": self.request},
#         )
