from django import forms

class SellCarForm(forms.Form):
    transport_type = forms.IntegerField(
        required=True,
        error_messages={'required': "Оберіть тип транспорту"}
    )
    brand = forms.IntegerField(
        required=True,
        error_messages={'required': "Оберіть марку"}
    )
    model = forms.IntegerField(
        required=True,
        error_messages={'required': "Оберіть модель"}
    )
    year_produced = forms.IntegerField(
        required=True,
        widget=forms.Select(attrs={'class': 'form-control select-custom'}),
        error_messages={'required': "Оберіть рік випуску"}
    )
    mileage = forms.IntegerField(
        required=True,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'тис. км'}),
        error_messages={'required': "Вкажіть пробіг", 'invalid': "Введіть число"}
    )
    body_type = forms.CharField(
        required=True,
        widget=forms.Select(attrs={'class': 'form-control select-custom'},
                            choices=[('sedan', 'Седан'), ('suv', 'Позашляховик'), ('hatchback', 'Хетчбек')]),
        error_messages={'required': "Оберіть тип кузова"}
    )
    generation = forms.CharField(required=False)
    modification = forms.CharField(required=False)
    equipment = forms.CharField(required=False)

    region = forms.IntegerField(
        required=True,
        error_messages={'required': "Оберіть регіон"}
    )
    city = forms.IntegerField(
        required=True,
        error_messages={'required': "Оберіть місто"}
    )

    vin_code = forms.CharField(
        required=False,
        max_length=17,
        error_messages={'max_length': "VIN-код не може бути довшим за 17 символів"}
    )
    is_owner = forms.BooleanField(required=False)

    price = forms.DecimalField(
        required=True,
        widget=forms.NumberInput(attrs={'class': 'price-input-field', 'autocomplete': 'off'}),
        error_messages={'required': "Вкажіть ціну", 'invalid': "Введіть коректну ціну"}
    )
    currency = forms.CharField(required=True, initial='USD')

    seller_phone = forms.CharField(
        required=True,
        error_messages={'required': "Вкажіть номер телефону"}
    )
    terms_agreement = forms.BooleanField(
        required=True,
        error_messages={'required': "Ви маєте погодитися з умовами"}
    )

    youtube_link = forms.URLField(
        required=False,
        error_messages={'invalid': "Введіть коректне посилання на YouTube"}
    )

    def clean(self):
        cleaned_data = super().clean()
        images = self.files.getlist('images') if self.files else []

        if not images:
            raise forms.ValidationError("images:Додайте хоча б одну фотографію вашого авто")

        return cleaned_data


    def clean_mileage(self):
        val = self.cleaned_data.get('mileage')
        if val is not None and val < 0:
            raise forms.ValidationError("Пробіг не може бути від'ємним!")
        return val

    def clean_price(self):
        val = self.cleaned_data.get('price')
        if val is not None and val < 0:
            raise forms.ValidationError("Ціна не може бути від'ємною!")
        return val