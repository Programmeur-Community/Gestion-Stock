from flask import Blueprint, render_template, redirect, url_for, flash, abort, g, request
from flask_security import auth_required, roles_accepted, verify_password, current_user
from sqlalchemy import select
from ....extensions import db
from ....models import Category
from .forms import *

categories_bp = Blueprint("categories", __name__)


@categories_bp.url_value_preprocessor
def pull_category_id(endpoint, value):
  """
    Cette fonction est un processeur qui s'exécute avant `load_category` (`before_request`).
    Elle permet d'éviter de mettre un `category_id` en paramètre de chaque fonction (route).
    
    Exemple :

    .. code-block:: python
      @categories_bp.route("/<int:category_id>")
      def get_category(category_id):  # ici
        return f"ID Catégorie {category_id}"

    Ainsi, elle pourra :

    - Parser toute URL de ce Blueprint `categories`.
    - Récupérer le paramètre `category_id` de chaque route, le définissant explicitement.
    - Stocker sa valeur dans un contexte global Flask pour la réutilisation.
  """
  g.category_id = value.pop("category_id", None)


@categories_bp.before_request
@auth_required()
def load_category():
  """
    Cette fonction est exécutée avant chaque requete de ce Blueprint (`categories`).
    Étant donné que le processeur `pull_category_id` s'exécute avant celle-ci, elle
    utilise `g.category_id` pour vérifier l'existance de la catégorie.

    Si `category_id` n'existe pas (le cas d'une route `@categories_bp.route("/")`),
    `g.current_category` sera `None` pour la route actuelle.

    Une erreur 404 est levée si la catégorie n'est pas trouvée.
  """
  if g.category_id:
    category = db.session.scalar(
      select(Category)
      .where(
        Category.id == g.category_id,
        Category.store_id == g.current_store.id
      )
    )

    if category is None:
      abort(404)
    
    g.current_category = category
  else:
    g.current_category = None


@categories_bp.route("/")
@auth_required()
def index():
  add_category_form = AddCategoryForm()
  search_category_form = SearchCategoryForm()

  query = request.args.get("search_term", "").strip()

  categories = g.current_store.categories

  return render_template(
    "store/categories/index.html",
    categories=categories,
    query=query,
    add_category_form=add_category_form,
    search_category_form=search_category_form
  )


@categories_bp.route("/create", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def create_category():
  add_category_form = AddCategoryForm()

  if add_category_form.validate_on_submit():
    name = add_category_form.name.data
    description = add_category_form.description.data

    if g.current_store.is_deleted == True:
      flash("Cette boutique est archivée ou désactivée par un administrateur.", "error")
      return redirect(url_for("stores.categories.index"))

    new_category = Category(
      name=name,
      description=description,
      store_id=g.store_id
    )

    db.session.add(new_category)
    db.session.commit()

    flash(f"Nouvelle catégorie créée : \"{new_category.name}\".", "success")
    return redirect(url_for("stores.categories.index"))
  else:
    for _, errors in add_category_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.categories.index"))


@categories_bp.route("/<int:category_id>")
@auth_required()
def category_item():
  update_category_form = UpdateCategoryForm()
  delete_category_form = DeleteCategory()
  
  return render_template(
    "store/categories/category.html",
    category=g.current_category,
    update_category_form=update_category_form,
    delete_category_form=delete_category_form
  )


@categories_bp.route("/<int:category_id>/update", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def update_category():
  update_category_form = UpdateCategoryForm()

  if update_category_form.validate_on_submit():
    name = update_category_form.name.data
    description = update_category_form.description.data
    
    if g.current_store.is_deleted == True:
      flash("Impossible de mettre à jour cette catégorie car la boutique dans laquelle elle figure, est archivée ou désactivée par un administrateur.", "error")
      return redirect(url_for("stores.categories.category_item", category_id=g.current_category.id))

    g.current_category.name = name
    g.current_category.description = description
    g.current_category.store_id = g.store_id

    db.session.commit()
    flash("La catégorie a été mise à jour avec succès !", "success")
    return redirect(url_for("stores.categories.category_item", category_id=g.current_category.id))
  else:
    for _, errors in update_category_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.categories.category_item", category_id=g.current_category.id))


@categories_bp.route("/<int:category_id>/delete", methods=["POST"])
@auth_required()
@roles_accepted("admin", "vendeur")
def delete_category():
  delete_category_form = DeleteCategory()

  if delete_category_form.validate_on_submit():
    user_password = delete_category_form.password.data

    if not verify_password(user_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.categories.category_item", category_id=g.current_category.id))

    db.session.delete(g.current_category)
    db.session.commit()

    flash(f"La catégorie \"{g.current_category.name}\" a été définitivement supprimée.", "success")
    return redirect(url_for("stores.categories.index"))
  else:
    for _, errors in delete_category_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("stores.categories.category_item", category_id=g.current_category.id))
