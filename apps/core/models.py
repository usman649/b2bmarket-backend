from django.db import models
from ckeditor.fields import RichTextField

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

class AboutUs(CreatedUpdatedAbstractModel):
    information = RichTextField()

    class Meta:
        verbose_name_plural = "About Us"
        verbose_name = "About Us"

    def __str__(self):
        return self.information

class AboutUsImages(CreatedUpdatedAbstractModel):
    image = models.ImageField(upload_to="aboutus/media/")

    class Meta:
        verbose_name_plural = "About Us Images"
        verbose_name = "About Us Images"

    def __int__(self):
        return self.image
