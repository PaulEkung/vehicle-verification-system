from django import forms


class ImageUploadForm(forms.Form):
    image = forms.ImageField(
        label="Vehicle / plate image",
        widget=forms.ClearableFileInput(attrs={"accept": "image/*"}),
    )
