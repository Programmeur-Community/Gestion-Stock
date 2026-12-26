from flask_wtf import FlaskForm
from flask_wtf.form import _Auto
from wtforms import StringField, IntegerField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Optional, Length
from ....models import Product, Store
from ....extensions import db
from sqlalchemy import select
from .utils import str_strip, str_upper

class AddStockMovement(FlaskForm):
  def __init__(self, store_id, formdata=_Auto, **kwargs):
    super().__init__(formdata, **kwargs)
    self.product.choices = [
      (p.id, p.name) for p in db.session.scalars(
        select(Product).join(Store).where(Store.id == store_id).order_by(Product.created_at.desc())
      ).all()
    ]

  product = SelectField(
    "Produit concerné *",
    validators=[DataRequired("Le choix du produit est requis")],
    coerce=int
  )
  type = SelectField(
    "Type de flux *",
    validators=[DataRequired("Le choix d'un type de flux est requis")],
    choices=[
      ("IN", "Entrée"),
      ("OUT", "Sortie")
    ]
  )
  quantity = IntegerField(
    "Quantité d'unités *",
    validators=[DataRequired("La quantité d'unité est requise")],
  )
  reason = SelectField(
    "Motif / Justificatif *",
    validators=[DataRequired("Le motif pour le mouvement est requis")],
    choices=[
      ("Réception commande fournisseur", "Réception commande fournisseur"),
      ("Réapprovisionnement", "Réapprovisionnement"),
      ("Commande client", "Commande client"),
    ]
  )
  reference = StringField(
    "Numéro de bon / Réf. Document",
    validators=[
      Optional(),
      Length(
        max=15,
        message="Le numéro de référence est trop long. Max : 15 caratères."
      )
    ],
    filters=[str_strip, str_upper],
    render_kw={"placeholder": "BL-2026-8841"},
  )
  comment = TextAreaField(
    "Commentaire logistique / Notes",
    validators=[
      Optional(),
      Length(
        max=300,
        message="Le commentaire est trop long. Max : 300 caratères."
      )
    ],
    filters=[str_strip],
    render_kw={"rows": 5}
  )
  submit = SubmitField("Valider le mouvement de stock")
