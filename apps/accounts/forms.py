from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from allauth.account.forms import SignupForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('email', 'username',)

class CustomUserChangeForm(UserChangeForm):

    class Meta:
        model = CustomUser
        fields = ('email', 'username',)

class AppCustomSignupForm(SignupForm):
    first_name = forms.CharField(max_length=25, label='First Name')
    last_name = forms.CharField(max_length=25, label='Last Name')
    user_type = forms.ChoiceField(
        choices=[('student', 'Student'), ('donor', 'Donor')],
        widget=forms.RadioSelect,
        label='User Type'
    )

    field_order = ["first_name", "last_name", "user_type", "email", "password1", "password2"]

    def save(self, request):
        # Call the parent class's save method.
        user = super(AppCustomSignupForm, self).save(request)

        # Set user type based on the selected option.
        user_type = self.cleaned_data.get('user_type')
        if user_type == 'student':
            user.is_student = True
            user.is_donor = False
        elif user_type == 'donor':
            user.is_student = False
            user.is_donor = True

        # Save the user instance with the updated fields.
        user.save()

        return user
