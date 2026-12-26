from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_security import auth_required, roles_accepted, logout_user, url_for_security, current_user, SQLAlchemyUserDatastore
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ...models import User, Role, Store
from ...extensions import db
from .forms import *

main_bp = Blueprint("main", __name__)

user_datastore = SQLAlchemyUserDatastore(db, User, Role)


@main_bp.route("/")
@auth_required()
def index():
  stmt = (
    select(Store)
    .options(
      selectinload(Store.products),
      selectinload(Store.categories),
    )
    .order_by(Store.created_at.desc())
  )

  if not current_user.has_role("admin"):
    stmt = stmt.where(Store.seller_id == current_user.id)
  
  stores = db.session.scalars(stmt).all()

  return render_template(
    "main/index.html",
    stores=stores,
  )


@main_bp.route("/new-store", methods=["GET", "POST"])
@auth_required()
@roles_accepted("admin")
def create_store():
  add_store_form = AddStoreForm()

  if request.method == "POST":
    if add_store_form.validate_on_submit():
      name = add_store_form.name.data
      description = add_store_form.description.data

      existing_store = db.session.scalar(select(Store).where(Store.name == name))
      if existing_store:
        flash("Cette boutique existe déjà.", "error")
        return redirect(url_for("main.create_store"))

      new_store = Store(name=name, description=description)

      db.session.add(new_store)
      db.session.commit()

      flash(f"La boutique \"{new_store.name}\" a été créée avec succès !", "success")
      return redirect(url_for("main.index"))
    else:
      for _, errors in add_store_form.errors.items():
        for error in errors:
          flash(error, "error")
      return redirect(url_for("main.create_store"))
  else:
    return render_template(
      "main/new_store.html",
      add_store_form=add_store_form,
    )


@main_bp.route("/account", methods=["GET", "POST"])
@auth_required()
def manage_account():
  account_user_form = AccountUserForm()

  if request.method == "POST":
    if account_user_form.validate_on_submit():
      name = account_user_form.name.data
      phone = account_user_form.phone.data
  
      current_user.name = name
      current_user.phone = phone
  
      db.session.commit()
      flash("Vos informations ont été mis à jour avec succès !", "success")
      return redirect(url_for("main.manage_account"))
    else:
      for _, errors in account_user_form.errors.items():
        for error in errors:
          flash(error, "error")
      return redirect(url_for("main.manage_account"))
  else:
    return render_template(
      "main/account.html",
      account_user_form=account_user_form,
    )


@main_bp.route("/logout", methods=["GET", "POST"])
@auth_required()
def logout():
  logout_user_form = LogoutForm()

  if request.method == "POST":
    if logout_user_form.validate_on_submit():    
      logout_user()
      return redirect(url_for_security("login"))
    else:
      for _, errors in logout_user_form.errors.items():
        for error in errors:
          flash(error, "error")
      return redirect(url_for("main.index"))
  else:
    return render_template(
      "main/logout.html",
      logout_user_form=logout_user_form
    )
