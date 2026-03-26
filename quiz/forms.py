from django import forms

class FileUploadForm(forms.Form):
    title = forms.CharField(max_length=255, required=True, help_text="Title for the generated quiz")
    category = forms.ModelChoiceField(queryset=None, required=True)
    time_limit = forms.IntegerField(initial=10, min_value=1, help_text="Time limit in minutes")
    file = forms.FileField(help_text="Upload CSV or TXT file")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import Category
        self.fields['category'].queryset = Category.objects.all()
