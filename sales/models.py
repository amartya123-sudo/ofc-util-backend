from django.db import models
from decimal import Decimal
from firm.models import Firm


class Item(models.Model):

    item_name = models.CharField(
        max_length=100,
        unique=True
    )

    hsn_code = models.CharField(
        max_length=20
    )

    gst_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.item_name


class Sale(models.Model):

    firm = models.ForeignKey(
        Firm,
        on_delete=models.CASCADE,
        related_name="sales"
    )

    sale_date = models.DateField()

    can_edit = models.BooleanField(default=False)

    edit_request_pending = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = (
            "firm",
            "sale_date"
        )

    def __str__(self):
        return f"{self.firm.firm_name} - {self.sale_date}"


class SaleItem(models.Model):

    sale = models.ForeignKey(
        Sale,
        related_name="items",
        on_delete=models.CASCADE
    )

    item = models.ForeignKey(
        Item,
        on_delete=models.CASCADE
    )

    qty = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    rate = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    taxable_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    cgst_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    sgst_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    def save(self, *args, **kwargs):

        gst_rate = self.item.gst_rate

        if gst_rate > 0:

            self.taxable_amount = (
                self.amount * Decimal("100")
            ) / (
                Decimal("100") + gst_rate
            )
            print(self.taxable_amount)
            gst_amount = self.amount - self.taxable_amount

            self.cgst_amount = gst_amount / Decimal("2")
            self.sgst_amount = gst_amount / Decimal("2")

        else:

            self.taxable_amount = self.amount
            self.cgst_amount = Decimal("0")
            self.sgst_amount = Decimal("0")

        super().save(*args, **kwargs)