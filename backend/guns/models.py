from django.db import models


class GunUpload(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='guns/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.uploaded_at:%Y-%m-%d %H:%M:%S})"
