from flask import Blueprint, render_template, redirect, url_for, flash, g
from flask_security import auth_required
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ....models import StockMovement
from ....extensions import db
from .forms import *

movements_bp = Blueprint("movements", __name__)


@movements_bp.route("/")
@auth_required()
def index():
  add_stock_movement_form = AddStockMovement(store_id=g.current_store.id)

  movements = db.session.scalars(
    select(StockMovement)
    .join(Product)
    .where(Product.store_id == g.current_store.id)
    .order_by(StockMovement.created_at.desc())
  ).all()
  
  return render_template(
    "store/stock_movements/index.html",
    movements=movements,
    add_stock_movement_form=add_stock_movement_form
  )


@movements_bp.route("/create", methods=["POST"])
@auth_required()
def create_movement():
  add_stock_movement_form = AddStockMovement(store_id=g.current_store.id)

  if add_stock_movement_form.validate_on_submit():
    product_id = add_stock_movement_form.product.data
    movement_type = add_stock_movement_form.type.data
    quantity = add_stock_movement_form.quantity.data
    reference = add_stock_movement_form.reference.data
    reason = add_stock_movement_form.reason.data
    comment = add_stock_movement_form.comment.data

    new_movement = StockMovement(
      type=movement_type,
      quantity=quantity,
      reference=reference,
      reason=reason,
      comment=comment,
      product_id=product_id
    )

    db.session.add(new_movement)
    db.session.commit()
    
    flash(f"Nouveau mouvement \"{new_movement.reference}\" enregistré !", "success")
    return redirect(url_for("stores.movements.index"))
  else:
    for _, errors in add_stock_movement_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.movements.index"))
  
