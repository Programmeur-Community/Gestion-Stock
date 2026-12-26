from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import PasswordField, StringField, TextAreaField, SearchField, SubmitField
from wtforms.validators import DataRequired, Optional, Length
from .utils import str_strip

class AddCategoryForm(FlaskForm):
  name = StringField(
    "Nom de la catégorie *",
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
  submit = SubmitField("Ajouter")


class UpdateCategoryForm(AddCategoryForm):
  submit = SubmitField("Enregistrer")


class SearchCategoryForm(FlaskForm):
  search_term = SearchField(
    "Rechercher une catégorie",
    render_kw={"placeholder": "Rechercher par nom..."}
  )


class DeleteCategory(FlaskForm):
  password = PasswordField(
    "Votre mot de passe",
    validators=[DataRequired("Votre mot de passe est requis pour cette action.")],
    render_kw={"placeholder": "Saisissez votre mot de passe"}
  )
  submit = SubmitField("Supprimer")
