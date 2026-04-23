from django.db import models


class CreatedUpdatedAbstractModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]


class Faq(CreatedUpdatedAbstractModel):
    name = models.CharField(max_length=255)
    description = models.TextField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Contact(CreatedUpdatedAbstractModel):
    full_name = models.CharField(max_length=255)
    email = models.EmailField()
    topic = models.CharField(max_length=255)
    message = models.TextField()

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.full_name
