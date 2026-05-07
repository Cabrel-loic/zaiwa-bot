from django import forms
from .models import Chat


class ChatForm(forms.ModelForm):
    name = forms.CharField(
        widget=forms.TextInput(
            attrs={
                'class': 'search-input',
                'placeholder': 'Give your chat a clear name',
                'maxlength': '200',
            }
        )
    )
    description = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={
                'class': 'search-input min-h-[120px] resize-none',
                'placeholder': 'Describe what this chat is for (optional)',
                'rows': 5,
            }
        )
    )

    class Meta:
        model = Chat
        fields = ['name', 'description']
