from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SubmitField, TextAreaField, SelectField, EmailField
from wtforms.validators import DataRequired, Optional, Length, Email
from .utils import str_strip

class AccountUserForm(FlaskForm):
  name = StringField(
    "Nom complet *",
    validators=[DataRequired("Le nom est requis")],
    filters=[str_strip]
  )
  phone = IntegerField(
    "Téléphone (Optionnel)",
    validators=[Optional()],
    render_kw={"placeholder": "0890000000"}
  )
  submit = SubmitField("Enregistrer")


class AddStoreForm(FlaskForm):
  name = StringField(
    "Nom de la boutique *",
    validators=[DataRequired("Le nom est requis")],
    filters=[str_strip]
  )
  description = TextAreaField(
    "Description (Optionnel)",
    validators=[
      Optional(),
      Length(
        max=300,
        message="La description est trop longue. Nombre de caractères maximum : 300."
      )
    ],
    filters=[str_strip],
    render_kw={"rows": 5}
  )
  submit = SubmitField("Créer")


class UpdateUserForm(FlaskForm):
  name = StringField(
    "Nom complet *",
    validators=[DataRequired("Le nom est requis")],
    filters=[str_strip]
  )
  phone = IntegerField(
    "Téléphone (Optionnel)",
    validators=[Optional()],
    render_kw={"placeholder": "0890000000"}
  )
  role = SelectField(
    "Rôle *",
    validators=[DataRequired("Le rôle est requis")],
    coerce=str,
    choices=[
      ("vendeur", "Vendeur"),
      ("superviseur", "Superviseur")
    ]
  )
  submit = SubmitField("Enregistrer")


class AddUserForm(UpdateUserForm):
  email = EmailField(
    "Adresse e-mail *",
    validators=[
      DataRequired("L'adresse e-mail est requise"),
      Email("L'adresse e-mail est incorrecte."),
    ],
    filters=[str_strip]
  )
  submit = SubmitField("Créer")


class LogoutForm(FlaskForm):
  submit = SubmitField("Se déconnecter")
