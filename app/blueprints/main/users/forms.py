from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import StringField, EmailField, IntegerField, SelectField, SubmitField, PasswordField, SearchField
from wtforms.validators import DataRequired, Email, Optional
from .utils import str_strip
from ....extensions import db
from ....models import Role
from sqlalchemy import select

class UpdateUserForm(FlaskForm):
  def __init__(self, formdata=_Auto, **kwargs):
    super().__init__(formdata, **kwargs)
    self.role.choices = [
      (r.name, r.name.capitalize()) for r in db.session.scalars(
        select(Role).where(Role.name != "admin").order_by(Role.id.desc())
      ).all()
    ]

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
  submit = SubmitField("Ajouter")


class ActivateUserForm(FlaskForm):
  password = PasswordField(
    "Votre mot de passe",
    validators=[DataRequired("Votre mot de passe est requis pour cette action.")],
    render_kw={"placeholder": "Saisissez votre mot de passe"}
  )
  submit = SubmitField("Activer")


class DeactivateUserForm(ActivateUserForm):
  submit = SubmitField("Désactiver")


class DeleteUserForm(ActivateUserForm):
  submit = SubmitField("Supprimer")


class SearchUserForm(FlaskForm):
  search_term = SearchField(
    "Rechercher un utilisateur",
    render_kw={"placeholder": "Rechercher par nom, e-mail ou numéro de téléphone"}
  )
