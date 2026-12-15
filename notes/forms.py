from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    """Form for creating and editing notes with a tall content editor."""

    class Meta:
        model = Note
        fields = ["title", "body"]
        widgets = {
            "body": forms.Textarea(
                attrs={
                    "rows": 16,
                    "style": "min-height: 360px;",
                    "placeholder": "Escreva o conteúdo da sua nota...",
                }
            ),
        }
