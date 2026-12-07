from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# Наследуюсь от стандартной UserCreationForm, чтобы не писать проверку паролей вручную.
# Добавляю поле email.
class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    # Этот метод пробегается по всем полям и добавляет им класс 'form-control',
    # чтобы они красиво выглядели с моим CSS.
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

# Форма для редактирования профиля (только username и email, пароль менять тут нельзя)
class UserEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email")
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
        }
