from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import StringField, IntegerField, DecimalField, SelectField, TextAreaField, PasswordField, SearchField, SubmitField
from wtforms.validators import DataRequired, Optional, Length
from .utils import str_strip, str_upper
from ....models import Category, Supplier, Store
from ....extensions import db
from sqlalchemy import select

class AddProductForm(FlaskForm):
  name = StringField(
    "Nom du produit *",
    validators=[DataRequired("Le nom est requis")],
    filters=[str_strip]
  )
  description = TextAreaField(
    "Description & caractéristiques techniques (Optionnel)",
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
  reference = StringField(
    "SKU / Référence *",
    validators=[DataRequired("Le SKU / Référence est requis")],
    filters=[str_strip, str_upper]
  )
  purchase_price = DecimalField(
    "Prix d'achat unitaire *",
    validators=[DataRequired("Le prix d'achat unitaire du produit est requis")]
  )
  selling_price = DecimalField(
    "Prix de vente *",
    validators=[DataRequired("Le prix de vente du produit est requis")]
  )
  min_stock = IntegerField(
    "Stock d'alerte bas *",
    validators=[
      DataRequired("Le stock d'alerte bas est requis pour vous prevenir avant rupture de stock.")
    ],
    render_kw={"placeholder": 10}
  )
  submit = SubmitField("Créer")


class UpdateProductForm(AddProductForm):
  def __init__(self, store_id, formdata=_Auto, **kwargs):
    super().__init__(formdata, **kwargs)

    self.choice_category.choices.extend([
      (c.id, c.name) for c in db.session.scalars(
        select(Category).join(Store).where(Store.id == store_id).order_by(Category.created_at.desc())
      ).all()
    ])
    
    self.choice_supplier.choices.extend([
      (c.id, c.name) for c in db.session.scalars(
        select(Supplier).join(Store).where(Store.id == store_id).order_by(Supplier.created_at.desc())
      ).all()
    ])

  restocking_target = IntegerField(
    "Cible de réassort",
    validators=[Optional()],
    render_kw={"placeholder": 100}
  )
  choice_category = SelectField(
    "Catégorie",
    validators=[Optional()],
    choices=[(0, "Aucune")],
    coerce=int
  )
  choice_supplier = SelectField(
    "Fournisseur",
    validators=[Optional()],
    choices=[(0, "Aucun")],
    coerce=int
  )
  submit = SubmitField("Enregistrer")


class ArchiveProductForm(FlaskForm):
  password = PasswordField(
    "Votre mot de passe",
    validators=[DataRequired("Votre mot de passe est requis pour cette action.")],
    render_kw={"placeholder": "Saisissez votre mot de passe"}
  )
  submit = SubmitField("Archiver")


class RestoreProductForm(ArchiveProductForm):
  submit = SubmitField("Restaurer")


class SearchProductForm(FlaskForm):
  search_term = SearchField(
    "Rechercher un produit",
    render_kw={"placeholder": "Rechercher par nom, SKU..."}
  )
