from flask import Blueprint, render_template, redirect, url_for, flash, abort, g, request
from flask_security import auth_required, roles_accepted, verify_password, current_user
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from ....extensions import db
from ....models import Supplier
from .forms import *

suppliers_bp = Blueprint("suppliers", __name__, url_prefix="/suppliers")


@suppliers_bp.url_value_preprocessor
def pull_supplier_id(endpoint, value):
  """
    Cette fonction est un processeur qui s'exécute avant `load_supplier` (`before_request`).
    Elle permet d'éviter de mettre un `supplier_id` en paramètre de chaque fonction (route).
    
    Exemple :

    .. code-block:: python
      @product_bp.route("/<int:supplier_id>")
      def get_supplier(supplier_id):  # ici
        return f"ID Fournisseur {supplier_id}"

    Ainsi, elle pourra :

    - Parser toute URL de ce Blueprint `suppliers`.
    - Récupérer le paramètre `supplier_id` de chaque route, le définissant explicitement.
    - Stocker sa valeur dans un contexte global Flask pour la réutilisation.
  """
  g.supplier_id = value.pop("supplier_id", None)


@suppliers_bp.before_request
@auth_required()
def load_supplier():
  """
    Cette fonction est exécutée avant chaque requete de ce Blueprint (`suppliers`).
    Étant donné que le processeur `pull_supplier_id` s'exécute avant celle-ci, elle
    utilise `g.supplier_id` pour vérifier l'existance du fournisseur.

    Si `supplier_id` n'existe pas (le cas d'une route `@suppliers_bp.route("/")`),
    `g.current_supplier` sera `None` pour la route actuelle.

    Une erreur 404 est levée si le fournisseur n'est pas trouvé.
  """
  if g.supplier_id:
    supplier = db.session.scalar(
      select(Supplier).where(
        Supplier.id == g.supplier_id,
        Supplier.store_id == g.current_store.id
      )
    )
    
    if supplier is None:
      abort(404)
    
    g.current_supplier = supplier
  else:
    g.current_supplier = None


@suppliers_bp.route("/")
@auth_required()
def index():
  add_supplier_form = AddSupplierForm()
  search_supplier_form = SearchSupplierForm()

  query = request.args.get("search_term", "").strip()

  stmt = (
    select(Supplier)
    .where(Supplier.store_id == g.current_store.id)
    .order_by(Supplier.created_at.desc())
  )

  if query:
    stmt = (
      select(Supplier)
      .where(
        Supplier.name.ilike(f"%{query}%"),
        Supplier.store_id == g.current_store.id
      )
      .order_by(Supplier.created_at.desc())
    )

  suppliers = db.session.scalars(stmt).all()

  return render_template(
    "store/suppliers/index.html",
    suppliers=suppliers,
    query=query,
    add_supplier_form=add_supplier_form,
    search_supplier_form=search_supplier_form
  )


@suppliers_bp.route("/create", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def create_supplier():
  add_supplier_form = AddSupplierForm()

  if add_supplier_form.validate_on_submit():
    name = add_supplier_form.name.data
    email = add_supplier_form.email.data
    phone = add_supplier_form.phone.data
    address = add_supplier_form.address.data

    existing_supplier = db.session.scalar(
      select(Supplier).where(Supplier.name == name)
    )

    if existing_supplier is not None:
      flash("Ce fournisseur existe déjà.", "error")
      return redirect(url_for("stores.suppliers.index"))

    new_supplier = Supplier(
      name=name,
      email=email,
      phone=phone,
      address=address,
      store_id=g.current_store.id
    )

    db.session.add(new_supplier)
    db.session.commit()

    flash(f"Le fournisseur \"{new_supplier.name}\" a été créé avec succès !", "success")
    return redirect(url_for("stores.suppliers.index"))
  else:
    for _, errors in add_supplier_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.suppliers.index"))


@suppliers_bp.route("/<int:supplier_id>")
@auth_required()
def supplier_item():
  update_supplier_form = UpdateSupplierForm()
  delete_supplier_form = DeleteSupplier()

  return render_template(
    "store/suppliers/supplier.html",
    supplier=g.current_supplier,
    update_supplier_form=update_supplier_form,
    delete_supplier_form=delete_supplier_form
  )


@suppliers_bp.route("/<int:supplier_id>/update", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def update_supplier():
  update_supplier_form = UpdateSupplierForm()

  if update_supplier_form.validate_on_submit():
    name = update_supplier_form.name.data
    email = update_supplier_form.email.data
    phone = update_supplier_form.phone.data
    address = update_supplier_form.address.data

    existing_supplier = db.session.scalar(
      select(Supplier).where(Supplier.name == name)
    )
    if existing_supplier is not None:
      flash("Ce fournisseur existe déjà.", "error")
      return redirect(url_for("stores.suppliers.supplier_item", supplier_id=g.current_supplier.id))

    g.current_supplier.name = name
    g.current_supplier.email = email
    g.current_supplier.phone = phone
    g.current_supplier.address = address

    db.session.commit()
    flash("Le fournisseur a été mis à jour avec succès !", "success")
    return redirect(url_for("stores.suppliers.supplier_item", supplier_id=g.current_supplier.id))
  else:
    for _, errors in update_supplier_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.suppliers.supplier_item", supplier_id=g.current_supplier.id))


@suppliers_bp.route("/<int:supplier_id>/delete", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def delete_supplier():
  delete_supplier_form = DeleteSupplier()

  if delete_supplier_form.validate_on_submit():
    user_password = delete_supplier_form.password.data

    if not verify_password(user_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.suppliers.supplier_item", supplier_id=g.current_supplier.id))

    db.session.delete(g.current_supplier)
    db.session.commit()

    flash(f"Le fournisseur \"{g.current_supplier.name}\" a été définitivement supprimé.", "success")
    return redirect(url_for("stores.suppliers.index"))
  else:
    for _, errors in delete_supplier_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.suppliers.supplier_item", supplier_id=g.current_supplier.id))
