
from django import forms

from . models import ShippingAddress

class ShippingForm(forms.ModelForm):

    class Meta:

        model = ShippingAddress

        fields = ['full_name', 'email', 'address1', 'address2', 'city', 'state', 'zipcode']
        exclude = ['user',]






class DemoCheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=300)
    email = forms.EmailField(max_length=255)
    address1 = forms.CharField(max_length=300)
    address2 = forms.CharField(max_length=300, required=False)
    city = forms.CharField(max_length=255)
    state = forms.CharField(max_length=255, required=False)
    zipcode = forms.CharField(max_length=255, required=False)
