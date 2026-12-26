from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import StringField, IntegerField, SelectField, TextAreaField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Optional, Length
from .utils import str_strip
from ....models import User, Role
from ....extensions import db
from sqlalchemy import select

class AssignSellerForm(FlaskForm):
  def __init__(self, formdata=_Auto, **kwargs):
    super().__init__(formdata, **kwargs)

    self.choice_seller.choices = [
      (s.id, s.name) for s in db.session.scalars(
        select(User)
        .where(User.roles.any(Role.name != "admin"))
        .order_by(User.create_datetime.desc())
      ).all()
    ]

  choice_seller = SelectField(
    "Choisir un vendeur",
    validate_choice=[DataRequired("Le choix d'un vendeur est requis")],
    coerce=int
  )
  submit = SubmitField("Affecter")


class UpdateStoreForm(FlaskForm):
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
        message="La description est trop longue. Max : 300 caratères."
      )
    ],
    filters=[str_strip],
    render_kw={"rows": 5}
  )
  submit = SubmitField("Enregistrer")


class ArchiveStoreForm(FlaskForm):
  password = PasswordField(
    "Votre mot de passe",
    validators=[DataRequired("Votre mot de passe est requis pour cette action.")],
    render_kw={"placeholder": "Saisissez votre mot de passe"}
  )
  submit = SubmitField("Archiver")


class RestoreStoreForm(ArchiveStoreForm):
  submit = SubmitField("Restaurer")


class DeleteStoreForm(ArchiveStoreForm):
  submit = SubmitField("Supprimer")
