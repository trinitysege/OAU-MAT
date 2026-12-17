from django import forms


class ObservationCSVUploadForm(forms.Form):
    file = forms.FileField(help_text="Upload a UTF-8 CSV file using the documented OAU-MAT observation columns.")

    def clean_file(self):
        uploaded = self.cleaned_data["file"]
        if not uploaded.name.lower().endswith(".csv"):
            raise forms.ValidationError("Please upload a .csv file.")
        if uploaded.size > 5 * 1024 * 1024:
            raise forms.ValidationError("The CSV file must be no larger than 5 MB.")
        return uploaded
