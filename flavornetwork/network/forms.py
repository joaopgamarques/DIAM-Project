from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Challenge, Comment, Profile, Recipe, RecipeChallenge


class UserRegistrationForm(UserCreationForm):
    """Registration form with first name, last name, and email."""
    first_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(max_length=50, widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['class'] = 'form-control'
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].widget.attrs['class'] = 'form-control'


class ProfileForm(forms.ModelForm):
    """Form for editing user profile information."""
    class Meta:
        model = Profile
        fields = ['culinary_preferences', 'dietary_restrictions', 'image']
        widgets = {
            'culinary_preferences': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'dietary_restrictions': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }


class RecipeForm(forms.ModelForm):
    """Form for creating and editing recipes."""
    class Meta:
        model = Recipe
        fields = [
            'title', 'description', 'ingredients', 'preparation_steps',
            'preparation_time', 'images', 'status',
            'calories', 'fat', 'carbs', 'proteins',
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control'}),
            'preparation_steps': forms.Textarea(attrs={'class': 'form-control'}),
            'preparation_time': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(choices=Recipe.STATUS_CHOICES, attrs={'class': 'form-control'}),
            'calories': forms.TextInput(attrs={'class': 'form-control'}),
            'carbs': forms.TextInput(attrs={'class': 'form-control'}),
            'proteins': forms.TextInput(attrs={'class': 'form-control'}),
            'fat': forms.TextInput(attrs={'class': 'form-control'}),
            'images': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preparation_time'].label = "Preparation time (minutes)"
        self.fields['calories'].label = "Calories (kcal per serving)"
        self.fields['fat'].label = "Fat (grams per serving)"
        self.fields['carbs'].label = "Carbohydrates (grams per serving)"
        self.fields['proteins'].label = "Proteins (grams per serving)"


class ChallengeForm(forms.ModelForm):
    """Form for creating and editing cooking challenges."""
    class Meta:
        model = Challenge
        fields = ['title', 'description', 'start_date', 'end_date', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control'}),
            'start_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}, format='%Y-%m-%dT%H:%M'),
            'end_date': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}, format='%Y-%m-%dT%H:%M'),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['start_date'].input_formats = ('%Y-%m-%dT%H:%M',)
        self.fields['end_date'].input_formats = ('%Y-%m-%dT%H:%M',)


class RecipeSubmissionForm(forms.ModelForm):
    """Form for submitting a recipe to a challenge."""
    challenge = forms.ModelChoiceField(queryset=Challenge.objects.all())
    recipe = forms.ModelChoiceField(queryset=Recipe.objects.none())

    class Meta:
        model = RecipeChallenge
        fields = ['challenge', 'recipe']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['recipe'].queryset = Recipe.objects.filter(user=user)


class CommentForm(forms.ModelForm):
    """Form for creating comments on recipes."""
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
