from django import forms

class UploadOHLCVForm(forms.Form):
    ticker = forms.CharField(label="Stock Ticker", max_length=10)
    csv_file = forms.FileField()

    def clean_csv_file(self):
        f = self.cleaned_data["csv_file"]
        if not f.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a CSV file.")
        return f