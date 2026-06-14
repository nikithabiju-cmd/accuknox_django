from django.db import models


# A simple model we use across all three signal demos.
# We just need something we can call .save() on so the signals fire.

class Order(models.Model):
    item = models.CharField(max_length=100)

    def __str__(self):
        return self.item
