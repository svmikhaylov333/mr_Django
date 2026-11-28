from PIL import Image
from django.forms import ModelForm
from django.core.exceptions import ValidationError
from catalog.models import Product

FORBIDDEN_WORDS = ["казино", "криптовалюта",
                   "крипта", "биржа", "дешево",
                   "бесплатно", "обман", "полиция", "радар",]
class ProductForm(ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'category', 'image', 'is_published']

        # fields = "__all__"
        # exclude = ('name',)


    def __init__(self, *args, **kwargs):
        super(ProductForm, self).__init__(*args, **kwargs)
        
        if self.instance and self.instance.pk:
            self.fields['name'].disabled = True


        self.fields['name'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Введите название продукта'
        })
        self.fields['description'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Заполните описание'
        })
        self.fields['price'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Укажите цену',
        })

        self.fields['category'].widget.attrs.update({
            'class': 'form-select',
        })

        self.fields['image'].widget.attrs.update({
            'class': 'form-control',
        })
        # Добавление красной рамки при ошибке
        for field_name, field in self.fields.items():
            if self.errors.get(field_name):
                field.widget.attrs['class'] += ' is-invalid'


    def clean_description(self):
        description = self.cleaned_data.get('description')
        found = [w for w in FORBIDDEN_WORDS if w.lower() in description.lower()]
        if found:
            raise ValidationError(f'Описание содержит запрещенные слова: {",".join(found)}')
        return description

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price < 0:
            raise ValidationError('Цена не может быть отрицательной.')
        return price

    def clean_image(self):
        image = self.cleaned_data.get('image')
        max_size = 5242880  # 5Mb

        if not image:
            return image
        if image.size > max_size:
            raise ValidationError(f"Файл слишком большой. Максимальный размер — 5 МБ")
        try:
            img = Image.open(image)
            if img.format not in ('JPEG', 'PNG'):
                raise ValidationError('Недопустимый формат')
        except Exception:
            raise ValidationError('Недопустимый формат')

        return image


class ProductModeratorForm(ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'description', 'price', 'category', 'image', 'is_published']

    def __init__(self, *args, **kwargs):

        super(ProductModeratorForm, self).__init__(*args, **kwargs)

        for field_name, field in self.fields.items():
            if field_name != 'is_published':
                field.disabled = True

