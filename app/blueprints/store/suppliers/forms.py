from flask_wtf import FlaskForm
from wtforms import PasswordField, StringField, IntegerField, TextAreaField, SearchField, EmailField, SubmitField
from wtforms.validators import DataRequired, Optional, Length, Email
from .utils import str_strip

class AddSupplierForm(FlaskForm):
  name = StringField(
    "Nom du fournisseur *",
    validators=[DataRequired("Le nom est requis")],
    filters=[str_strip]
  )
  email = EmailField(
    "E-mail (Optionnel)",
    validators=[
      Optional(),
      Email("L'adresse e-mail est incorrecte.")
    ],
    filters=[str_strip]
  )
  phone = IntegerField(
    "Téléphone (Optionnel)",
    validators=[Optional()],
    render_kw={"placeholder": "0890000000"}
  )
  address = TextAreaField(
    "Adresse (Optionnel)",
    validators=[
      Optional(),
      Length(
        max=300,
        message="L'adresse est trop longue. Max : 300 caratères."
      )
    ],
    filters=[str_strip],
    render_kw={"rows": 5}
  )
  submit = SubmitField("Ajouter")


class UpdateSupplierForm(AddSupplierForm):
  submit = SubmitField("Enregistrer")


class SearchSupplierForm(FlaskForm):
  search_term = SearchField(
    "Rechercher un fournisseur",
    render_kw={"placeholder": "Rechercher par nom..."}
  )


class DeleteSupplier(FlaskForm):
  password = PasswordField(
    "Votre mot de passe",
    validators=[DataRequired("Votre mot de passe est requis pour cette action.")],
    render_kw={"placeholder": "Saisissez votre mot de passe"}
  )
  submit = SubmitField("Supprimer")
