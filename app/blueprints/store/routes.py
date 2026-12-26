from flask import Blueprint, render_template, abort, g
from flask_security import auth_required, current_user
from sqlalchemy import select, func
from ...extensions import db
from ...models import Store, Product, StockMovement
from .forms import *

store_bp = Blueprint("stores", __name__, url_prefix="/store/<int:store_id>")


@store_bp.url_value_preprocessor
def pull_store_id(endpoint, values):
  """
    Cette fonction s'exécute avant `load_store` (`before_request`).
    Elle permet d'éviter la répétition en mettant un `store_id` en paramètre
    de chaque fonction (`def`) de ce blueprint.
    
    Exemple :

    .. code-block:: python
      @store_bp.route("/<int:store_id>")
      def get_store(store_id):  # on évite ça ici
        return f"ID Boutique {store_id}"

    Ainsi, elle pourra :

    - Parser toute URL de ce Blueprint `stores`.
    - Récupérer le paramètre `store_id` de chaque route, le définissant explicitement.
    - Stocker sa valeur dans un contexte global Flask pour la réutilisation.
  """
  g.store_id = values.pop("store_id", None)


@store_bp.app_url_defaults
def add_store_id_to_url(endpoint, values):
  """
    Cette fonction a pour but d'éviter la répétition en mettant un `store_id` dans le
    `url_for()` pour une route qui en a besoin.
  """
  if hasattr(g, "store_id") and g.store_id is not None:
    if "store_id" not in values:
      values["store_id"] = g.store_id


@store_bp.before_request
@auth_required()
def load_store():
  """
    Cette fonction est exécutée avant chaque requete de ce Blueprint (`stores`).
    Étant donné que le processeur `pull_store_id` s'exécute avant celle-ci, elle
    utilise `g.store_id` pour vérifier l'existance de la boutique.

    Si `store_id` n'existe pas (le cas d'une route `@store_bp.route("/")`),
    `g.current_store` sera `None` pour la route actuelle.

    Une erreur 404 est levée si la boutique n'est pas trouvée.
  """
  if not g.store_id:
    abort(404)

  stmt = select(Store).where(Store.id == g.store_id)

  if not current_user.has_role("admin"):
    stmt = stmt.where(Store.seller_id == current_user.id)

  g.current_store = db.session.scalar(stmt)
  if g.current_store is None:
    abort(404)


@store_bp.route("/")
@auth_required()
def index():
  """
    Cette route affiche la page "Vue d'ensemble" d'une boutique.
  """

  # On récupère les 10 derniers produits
  last_products = db.session.scalars(
    select(Product)
    .where(Product.store_id == g.current_store.id)
    .order_by(Product.created_at.desc())
    .limit(10)
  ).all()

  # Tous les produits de la boutique
  count_all_products = db.session.scalar(
    select(func.count(Product.id)).where(Product.store_id == g.current_store.id)
  )

  # On calcule le nombre de produits ayant un stock positif
  count_products_available = db.session.scalar(
    select(func.count(Product.id))
    .where(
      Product.store_id == g.current_store.id,
    )
  )

  stats = {
    "count_all_products": count_all_products,
    "count_products_available": 0,
    "count_products_alert": 0,
    "count_products_sold_out": 0
  }

  return render_template(
    "store/index.html",
    stats=stats,
    last_products=last_products,
  )


@store_bp.route("/activity")
@auth_required()
def store_activity_page():
  """
    Cette route affiche la page d'activité d'une boutique.
  """
  return render_template("store/activity.html", store=g.current_store)
