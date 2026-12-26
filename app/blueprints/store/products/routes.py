from flask import Blueprint, render_template, redirect, url_for, flash, abort, g, request
from flask_security import auth_required, roles_accepted, verify_password, current_user
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from ....extensions import db
from ....models import Product
from .forms import *
from datetime import datetime, timezone

products_bp = Blueprint("products", __name__)


@products_bp.url_value_preprocessor
def pull_product_id(endpoint, value):
  """
    Cette fonction est un processeur qui s'exécute avant `load_product` (`before_request`).
    Elle permet d'éviter de mettre un `product_id` en paramètre de chaque fonction (route).
    
    Exemple :

    .. code-block:: python
      @product_bp.route("/<int:product_id>")
      def get_product(product_id):  # ici
        return f"ID Produit {product_id}"

    Ainsi, elle pourra :

    - Parser toute URL de ce Blueprint `products`.
    - Récupérer le paramètre `product_id` de chaque route, le définissant explicitement.
    - Stocker sa valeur dans un contexte global Flask pour la réutilisation.
  """
  g.product_id = value.pop("product_id", None)


@products_bp.before_request
@auth_required()
def load_product():
  """
    Cette fonction est exécutée avant chaque requete de ce Blueprint (`products`).
    Étant donné que le processeur `pull_product_id` s'exécute avant celle-ci, elle
    utilise `g.product_id` pour vérifier l'existance du produit.

    Si `product_id` n'existe pas (le cas d'une route `@product_bp.route("/")`),
    `g.current_product` sera `None` pour la route actuelle.

    Une erreur 404 est levée si le produit n'est pas trouvé.
  """
  if g.product_id:
    product = db.session.scalar(
      select(Product).where(
        Product.id == g.product_id,
        Product.store_id == g.current_store.id
      )
    )
    
    if product is None:
      abort(404)
    
    g.current_product = product
  else:
    g.current_product = None


@products_bp.route("/")
@auth_required()
def index():
  add_product_form = AddProductForm()
  search_product_form = SearchProductForm()

  query = request.args.get("search_term", "").strip()

  stmt = (
    select(Product)
    .where(Product.store_id == g.current_store.id)
    .order_by(Product.created_at.desc())
  )

  if query:
    stmt = (
      select(Product)
      .where(
        or_(
          Product.name.ilike(f"%{query}%"),
          Product.reference.ilike(f"%{query}%")
        ),
        Product.store_id == g.current_store.id
      )
      .order_by(Product.created_at.desc())
    )

  products = db.session.scalars(stmt).all()

  return render_template(
    "store/products/index.html",
    products=products,
    query=query,
    add_product_form=add_product_form,
    search_product_form=search_product_form
  )


@products_bp.route("/create", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def create_product():
  add_product_form = AddProductForm()

  if add_product_form.validate_on_submit():
    name = add_product_form.name.data
    description = add_product_form.description.data
    reference = add_product_form.reference.data
    purchase_price = add_product_form.purchase_price.data
    selling_price = add_product_form.selling_price.data
    min_stock = add_product_form.min_stock.data
    
    if g.current_store.is_deleted == True:
      flash("Cette boutique est archivée ou désactivée par un administrateur.", "error")
      return redirect(url_for("stores.products.index"))

    existing_product = db.session.scalar(
      select(Product).where(Product.reference == reference)
    )
    if existing_product is not None:
      flash("Un produit existe déjà avec ce Réf/SKU.", "error")
      return redirect(url_for("stores.products.index"))

    new_product = Product(
      name=name,
      description=description,
      reference=reference,
      purchase_price=purchase_price,
      selling_price=selling_price,
      min_stock=min_stock,
      store_id=g.store_id
    )

    db.session.add(new_product)
    db.session.commit()

    flash(f"Le produit \"{new_product.name}\" a été crée dans la boutique \"{new_product.store.name}\"", "success")
    return redirect(url_for("stores.products.index"))
  else:
    for _, errors in add_product_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.products.index"))


@products_bp.route("/<int:product_id>")
@auth_required()
def product_item():
  update_product_form = UpdateProductForm(store_id=g.current_store.id)
  archive_product_form = ArchiveProductForm()
  restore_product_form = RestoreProductForm()

  return render_template(
    "store/products/product.html",
    product=g.current_product,
    update_product_form=update_product_form,
    archive_product_form=archive_product_form,
    restore_product_form=restore_product_form
  )


@products_bp.route("/<int:product_id>/update", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def update_product():
  update_product_form = UpdateProductForm(store_id=g.current_store.id)

  if update_product_form.validate_on_submit():
    name = update_product_form.name.data
    description = update_product_form.description.data
    reference = update_product_form.reference.data
    purchase_price = update_product_form.purchase_price.data
    selling_price = update_product_form.selling_price.data
    min_stock = update_product_form.min_stock.data
    restocking_target = update_product_form.restocking_target.data
    choice_category = update_product_form.choice_category.data
    choice_supplier = update_product_form.choice_supplier.data

    existing_category = db.session.get(Category, choice_category)
    existing_supplier = db.session.get(Supplier, choice_supplier)

    if g.current_store.is_deleted == True:
      flash("Impossible de mettre à jour cette fiche produit car la boutique dans laquelle figure ce produit, est archivée ou désactivée par un administrateur.", "error")
      return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))

    existing_product = db.session.scalar(
      select(Product).where(Product.reference == reference)
    )
    if existing_product is not None:
      flash("Un produit existe déjà avec ce Réf/SKU.", "error")
      return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))

    g.current_product.name = name
    g.current_product.description = description
    g.current_product.reference = reference
    g.current_product.purchase_price = purchase_price
    g.current_product.selling_price = selling_price
    g.current_product.min_stock = min_stock
    g.current_product.restocking_target = restocking_target
    g.current_product.store_id = g.current_store.id

    if existing_category is not None:
      g.current_product.category_id = existing_category.id
    else:
      g.current_product.category_id = None
    
    if existing_supplier is not None:
      g.current_product.supplier_id = existing_supplier.id
    else:
      g.current_product.supplier_id = None

    db.session.commit()
    flash(f"La fiche produit \"{g.current_store.name}\" a été mise à jour avec succès !", "success")
    return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))
  else:
    for _, errors in update_product_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))


@products_bp.route("/<int:product_id>/archive", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def archive_product():
  archive_product_form = ArchiveProductForm()

  if archive_product_form.validate_on_submit():
    user_password = archive_product_form.password.data

    if not verify_password(user_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))

    g.current_product.is_deleted = True
    g.current_product.deleted_at = datetime.now(timezone.utc)
    
    db.session.commit()
    flash("Ce produit est archivé.", "success")
    return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))
  else:
    for _, errors in archive_product_form.errors.items():
      for error in errors:
        flash(error, "error")
    redirect(url_for("stores.products.product_item", product_id=g.current_product.id))


@products_bp.route("/<int:product_id>/restore", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def restore_product():
  restore_product_form = RestoreProductForm()

  if restore_product_form.validate_on_submit():
    user_password = restore_product_form.password.data

    if not verify_password(user_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))

    g.current_product.is_deleted = False
    g.current_product.deleted_at = None
    
    db.session.commit()
    flash(f"Le produit \"{g.current_product.name}\" a été restauré avec succès !", "success")
    return redirect(url_for("stores.products.product_item", product_id=g.current_product.id))
  else:
    for _, errors in restore_product_form.errors.items():
      for error in errors:
        flash(error, "error")
    redirect(url_for("stores.products.product_item", product_id=g.current_product.id))
