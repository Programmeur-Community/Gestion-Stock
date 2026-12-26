from flask import Blueprint, render_template, redirect, url_for, flash, g
from flask_security import auth_required, roles_required, verify_password, current_user
from sqlalchemy import select, func
from ....models import Product, Category, Supplier
from ....extensions import db
from .forms import *
from datetime import datetime, timezone

settings_bp = Blueprint("settings", __name__)


@settings_bp.route("/")
@auth_required()
@roles_required("admin")
def index():
  assign_seller_form = AssignSellerForm()
  update_store_form = UpdateStoreForm()
  archive_store_form = ArchiveStoreForm()
  restore_store_form = RestoreStoreForm()
  delete_store_form = DeleteStoreForm()

  all_products_count = db.session.scalar(
    select(func.count(Product.id)).where(Product.store_id == g.current_store.id)
  )

  all_categories_count = db.session.scalar(
    select(func.count(Category.id)).where(Category.store_id == g.current_store.id)
  )

  all_suppliers_count = db.session.scalar(
    select(func.count(Supplier.id)).where(Supplier.store_id == g.current_store.id)
  )
  
  return render_template(
    "store/settings/index.html",
    assign_seller_form=assign_seller_form,
    update_store_form=update_store_form,
    archive_store_form=archive_store_form,
    restore_store_form=restore_store_form,
    delete_store_form=delete_store_form,
    all_products_count=all_products_count,
    all_categories_count=all_categories_count,
    all_suppliers_count=all_suppliers_count
  )


@settings_bp.route("/assign-seller", methods=["POST"])
@auth_required()
@roles_required("admin")
def assign_seller():
  assign_seller_form = AssignSellerForm()

  if assign_seller_form.validate_on_submit():
    choice_seller = assign_seller_form.choice_seller.data

    existing_seller = db.session.get(User, choice_seller)
    if existing_seller is None:
      flash("Cet utilisateur n'existe pas.", "error")

    g.current_store.seller_id = existing_seller.id

    db.session.commit()

    flash(f"\"{existing_seller.name}\" a été affecté à cette boutique", "success")
    return redirect(url_for("stores.settings.index"))
  else:
    for _, errors in assign_seller_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.settings.index"))


@settings_bp.route("/update-store", methods=["POST"])
@auth_required()
@roles_required("admin")
def update_store():
  update_store_form = UpdateStoreForm()

  if update_store_form.validate_on_submit():
    store_name = update_store_form.name.data
    store_description = update_store_form.description.data

    g.current_store.name = store_name
    g.current_store.description = store_description

    db.session.commit()
    return redirect(url_for("stores.settings.index"))
  else:
    for _, errors in update_store_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.settings.index"))


@settings_bp.route("/archive-store", methods=["POST"])
@auth_required()
@roles_required("admin")
def archive_store():
  archive_store_form = ArchiveStoreForm()

  if archive_store_form.validate_on_submit():
    admin_password = archive_store_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.settings.index"))

    g.current_store.is_deleted = True
    g.current_store.deleted_at = datetime.now(timezone.utc)

    db.session.commit()

    flash(f"La boutique \"{g.current_store.name}\" a été archivée avec succès !", "success")
    return redirect(url_for("stores.settings.index"))
  else:
    for _, errors in archive_store_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.settings.index"))


@settings_bp.route("/restore-store", methods=["POST"])
@auth_required()
@roles_required("admin")
def restore_store():
  restore_store_form = RestoreStoreForm()

  if restore_store_form.validate_on_submit():
    admin_password = restore_store_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.settings.index"))

    g.current_store.is_deleted = False
    g.current_store.deleted_at = None

    db.session.commit()

    flash(f"La boutique \"{g.current_store.name}\" a été restaurée avec succès !", "success")
    return redirect(url_for("stores.settings.index"))
  else:
    for _, errors in restore_store_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.settings.index"))


@settings_bp.route("/delete-store", methods=["POST"])
@auth_required()
@roles_required("admin")
def delete_store():
  delete_store_form = DeleteStoreForm()

  if delete_store_form.validate_on_submit():
    admin_password = delete_store_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.settings.index"))

    db.session.delete(g.current_store)
    db.session.commit()

    flash(f"La boutique \"{g.current_store.name}\" a été supprimée avec succès !", "success")
    return redirect(url_for("main.index"))
  else:
    for _, errors in delete_store_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.settings.index"))
