from django.db import models

class Conversion(models.Model):
    OUTPUT_CHOICES = [
        ("video", "Video"),
        ("3d", "3D Model"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("processing", "Processing"),
        ("done", "Done"),
        ("failed", "Failed"),
    ]

    input_file = models.ImageField(upload_to="uploads/")
    output_file = models.FileField(upload_to="results/", blank=True, null=True)
    conversion_type = models.CharField(max_length=10, choices=OUTPUT_CHOICES)
    prompt = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.id} - {self.conversion_type} - {self.status}"
