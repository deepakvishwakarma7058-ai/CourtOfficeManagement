from django.db import models

class Case(models.Model):
    case_number = models.CharField(max_length=100)
    case_title = models.CharField(max_length=200)
    petitioner = models.CharField(max_length=200)
    respondent = models.CharField(max_length=200)

    advocate_name = models.CharField(max_length=200, blank=True, default="")
    judge_name = models.CharField(max_length=200, blank=True, default="")
    court_name = models.CharField(max_length=200, blank=True, default="")

    filing_date = models.DateField()
    hearing_date = models.DateField()

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Running', 'Running'),
        ('Closed', 'Closed'),
    ]

    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    remarks = models.TextField(blank=True)

    def __str__(self):
        return self.case_number

class Hearing(models.Model):
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name="hearings"
    )

    hearing_date = models.DateField()

    purpose = models.CharField(max_length=200)

    remarks = models.TextField(blank=True)

    next_hearing_date = models.DateField(null=True, blank=True)

    status = models.CharField(
        max_length=50,
        choices=[
            ("Scheduled", "Scheduled"),
            ("Completed", "Completed"),
            ("Adjourned", "Adjourned"),
        ],
        default="Scheduled",
    )

    def __str__(self):
        return f"{self.case.case_number} - {self.hearing_date}"    

class Document(models.Model):
    case = models.ForeignKey(
        Case,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    title = models.CharField(max_length=200)

    file = models.FileField(upload_to="documents/")

    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
    