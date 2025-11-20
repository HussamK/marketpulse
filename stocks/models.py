from django.db import models

class Stock(models.Model):
    ticker = models.CharField(max_length=10, db_index=True)
    date = models.DateField(db_index=True)
    open_price = models.DecimalField(max_digits=10, decimal_places=2)
    high_price = models.DecimalField(max_digits=10, decimal_places=2)
    low_price = models.DecimalField(max_digits=10, decimal_places=2)
    close_price = models.DecimalField(max_digits=10, decimal_places=2)
    volume = models.BigIntegerField()

    class Meta:
        # Prevents duplicate data
        unique_together = ['ticker', 'date']
        # Composite index on these queries to make them fast
        # Stock.objects.filter(ticker='AAPL', date__range=['2023-01-01', '2023-03-31'])
        indexes = [
            models.Index(fields=['ticker', 'date'])
        ]

    def __str__(self):
        return f"{self.ticker} - {self.date}"

class StockAnalytics(models.Model):
    """Pre-computed analytics to avoid calculating on every query"""
    stock = models.OneToOneField(Stock, on_delete=models.CASCADE, related_name = 'analytics')
    ma_7 = models.DecimalField(max_digits=10, decimal_places=2, null=True)
    ma_30 = models.DecimalField(max_digits=10, decimal_places=2, null=True)

    def __str__(self):
        return f"Analytics for {self.stock}"
    
class UploadJob(models.Model):
    """Track CSV upload jobs"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing','Processing'),
        ('completed','Completed'),
        ('failed','Failed'),
    ]

    file = models.FileField(upload_to='uploads/')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    error_message = models.TextField(blank=True)
    rows_processed = models.IntegerField(default=0)

    def __str__(self):
        return f"Upload {self.id} - {self.status}"