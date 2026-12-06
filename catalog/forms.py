from django import forms


class ProductSearchForm(forms.Form):
    q = forms.CharField(
        required=False,
        max_length=200,
        strip=True,
        error_messages={"max_length": "Search must be 200 characters or fewer."},
    )
    category = forms.ChoiceField(
        required=False,
        error_messages={"invalid_choice": "The selected category does not exist."},
    )
    tag = forms.MultipleChoiceField(
        required=False,
        error_messages={"invalid_choice": "One or more selected tags do not exist."},
    )

    def __init__(self, query_params, *, categories, tags):
        data = query_params.copy()
        names = (name for name in data.getlist("tag") if name.strip())
        data.setlist("tag", list(dict.fromkeys(names)))
        super().__init__(data=data)

        # The view has already loaded the choices for display.
        self.fields["category"].choices = [(category.name, category.name) for category in categories]
        self.fields["tag"].choices = [(tag.name, tag.name) for tag in tags]

    def clean_category(self):
        if len(self.data.getlist("category")) > 1:
            raise forms.ValidationError("Choose only one category.", code="multiple_categories")
        return self.cleaned_data["category"]
