from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
#フォームをまとめて作成
from .models import User, Talk

class SignUpForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "email",)

class LoginForm(AuthenticationForm):
    pass

class TalkForm(forms.ModelForm):
    class Meta:
        model = Talk
        fields = ("message",)

class UsernameChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username",)
        labels = {"username" : "新しいユーザー名"}
        help_texts = {"username": ""} 

class EmailChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("email",)
        labels = {"email": "メールアドレス変更"}
        help_texts = {"email": ""}

class FriendsSearchForm(forms.Form):
    keyword = forms.CharField( #CharField:文字列
        label = "検索", #
        required = True, 
        widget=forms.TextInput(attrs={"placeholder":"ユーザーで検索"}),
    )

class IconChangeForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("icon",)
        labels = {"icon":"アイコン画像"}
