# from rest_framework import status

# from apps.core.services import BaseService
# from apps.product.api.v1.repositories.attributes import (
#     AttributeRepository,
# )
# from apps.product.api.v1.serializers.attributes import (
#     AttributeCreateUpdateSerializer,
#     AttributeListSerializer,
# )


# class AttributeService(BaseService):
#     def __init__(self, request):
#         super().__init__(request)
#         self.db = AttributeRepository()

#     def get_attributes(self, *args, **kwargs):
#         attributes = self.db.get_attributes()
#         return self.get_response(
#             attributes,
#             AttributeListSerializer,
#             context={"request": self.request},
#             many=True,
#         )

#     def create_attribute(self, *args, **kwargs):
#         serializer = AttributeCreateUpdateSerializer(
#             data=self.request.data, context={"request": self.request}
#         )
#         serializer.is_valid(raise_exception=True)
#         attribute = serializer.save()
#         return self.get_response_object(
#             attribute, AttributeListSerializer, context={"request": self.request}
#         )

#     def delete_attribute(self, *args, **kwargs):
#         attribute = self.db.get_attribute(attribute_id=kwargs.get("id"))
#         attribute.delete()
#         return self.get_response_object(
#             context={"request": self.request},
#             status_code=status.HTTP_204_NO_CONTENT,
#         )

#     def get_attribute(self, *args, **kwargs):
#         attribute = self.db.get_attribute(attribute_id=kwargs.get("id"))
#         return self.get_response_object(
#             attribute, AttributeListSerializer, context={"request": self.request}
#         )

#     def update_attribute(self, *args, **kwargs):
#         attribute = self.db.get_attribute(attribute_id=kwargs.get("id"))
#         serializer = AttributeCreateUpdateSerializer(
#             data=self.request.data,
#             context={"request": self.request},
#             partial=True,
#             instance=attribute,
#         )
#         serializer.is_valid(raise_exception=True)
#         new_attribute = serializer.save()
#         return self.get_response_object(
#             new_attribute, AttributeListSerializer, context={"request": self.request}
#         )
