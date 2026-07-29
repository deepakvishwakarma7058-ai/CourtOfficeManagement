from django import forms
from .models import Case, Hearing
from .models import Document


class CaseForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = "__all__"

        widgets = {
            "case_number": forms.TextInput(attrs={"class": "form-control"}),
            "case_title": forms.TextInput(attrs={"class": "form-control"}),
            "petitioner": forms.TextInput(attrs={"class": "form-control"}),
            "respondent": forms.TextInput(attrs={"class": "form-control"}),

            "advocate_name": forms.TextInput(attrs={"class": "form-control"}),
            "judge_name": forms.TextInput(attrs={"class": "form-control"}),
            "court_name": forms.TextInput(attrs={"class": "form-control"}),

            "filing_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),
            "hearing_date": forms.DateInput(attrs={"type": "date", "class": "form-control"}),

            "status": forms.Select(attrs={"class": "form-select"}),
            "remarks": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }

class HearingForm(forms.ModelForm):
    class Meta:
        model = Hearing
        fields = "__all__"

        widgets = {
            "case": forms.Select(attrs={"class": "form-select"}),
            "hearing_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "purpose": forms.TextInput(attrs={"class": "form-control"}),
            "remarks": forms.Textarea(
                attrs={"class": "form-control", "rows": 3}
            ),
            "next_hearing_date": forms.DateInput(
                attrs={"type": "date", "class": "form-control"}
            ),
            "status": forms.Select(attrs={"class": "form-select"}),
        }        

class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ["title", "file"]        