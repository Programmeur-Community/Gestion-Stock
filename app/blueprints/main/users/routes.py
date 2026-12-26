from flask import Blueprint, render_template, redirect, url_for, flash, abort, g, request
from flask_security import auth_required, roles_accepted, hash_password, verify_password, current_user, SQLAlchemyUserDatastore
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from ....extensions import db
from ....models import User, Role
from .forms import *
import random

users_bp = Blueprint("users", __name__)

user_datastore = SQLAlchemyUserDatastore(db, User, Role)


@users_bp.url_value_preprocessor
def pull_user_id(endpoint, value):
  """
    Cette fonction s'exécute avant `load_user` (`before_request`).
    Elle permet d'éviter de mettre un `user_id` en paramètre de chaque fonction (route).
    
    Exemple :

    .. code-block:: python
      @users_bp.route("/<int:user_id>")
      def get_user(user_id):  # ici
        return f"ID Utilisateur {user_id}"

    Ainsi, elle pourra :

    - Parser toute URL de ce Blueprint `users`.
    - Récupérer le paramètre `user_id` de chaque route, le définissant explicitement.
    - Stocker sa valeur dans un contexte global Flask pour la réutilisation.
  """
  g.user_id = value.pop("user_id", None)


@users_bp.before_request
@auth_required()
def load_user():
  """
    Cette fonction est exécutée avant chaque requete de ce Blueprint (`users`).
    Étant donné que `pull_user_id` s'exécute avant celle-ci, elle utilise
    `g.user_id` pour vérifier l'existance de l'utilisateur.

    Si `user_id` n'existe pas (le cas d'une route `@users_bp.route("/")`),
    `g.current_user` sera `None` pour la route actuelle.

    Une erreur 404 est levée si l'utilisateur n'est pas trouvé.
  """
  if g.user_id:
    user = db.session.scalar(select(User).where(User.id == g.user_id))
    if user is None:
      abort(404)

    g.current_user = user
  else:
    g.current_user = None


@users_bp.route("/")
@auth_required()
@roles_accepted("admin", "superviseur")
def index():
  add_user_form = AddUserForm()

  users = db.session.scalars(
    select(User)
    .where(User.id != current_user.id)
    .options(selectinload(User.roles))
  ).all()

  return render_template(
    "main/users.html",
    users=users,
    add_user_form=add_user_form,
  )

@users_bp.route("/new", methods=["GET", "POST"])
@auth_required()
@roles_accepted("admin")
def create_user():
  add_user_form = AddUserForm()

  if request.method == "POST":
    if add_user_form.validate_on_submit():
      name = add_user_form.name.data
      email = add_user_form.email.data
      phone = add_user_form.phone.data
      role = add_user_form.role.data

      existing_user = user_datastore.find_user(email=email)
      if existing_user:
        flash("Cet utilisateur existe déjà.", "error")
        return redirect(url_for("main.users.create_user"))

      find_role = user_datastore.find_role(role)
      if find_role is None:
        flash("Ce rôle n'existe pas.", "error")
        return redirect(url_for("main.users.create_user"))

      user_password = f"{name.split()[0].lower()}@{random.randint(10000, 99999)}"

      new_user = user_datastore.create_user(
        name=name,
        email=email,
        phone=phone,
        password=hash_password(user_password)
      )
      user_datastore.add_role_to_user(new_user, find_role)

      db.session.commit()
      flash(f"{new_user.email} a été créé avec succès !", "success")
      return redirect(url_for("main.users.create_user"))
    else:
      for _, errors in add_user_form.errors.items():
        for error in errors:
          flash(error, "error")
      return redirect(url_for("main.users.create_user"))

  return render_template(
    "main/new_user.html",
    add_user_form=add_user_form,
  )


@users_bp.route("/<int:user_id>", methods=["GET", "POST"])
@auth_required()
@roles_accepted("admin")
def user_edit():
  update_user_form = UpdateUserForm()
  activate_user_form = ActivateUserForm()
  deactivate_user_form = DeactivateUserForm()
  delete_user_form = DeleteUserForm()

  if g.current_user.active is False:
    flash("Ce compte utilisateur est désactivé.", "error")

  if request.method == "POST":
    if update_user_form.validate_on_submit():
      name = update_user_form.name.data
      phone = update_user_form.phone.data
      role = update_user_form.role.data

      if g.current_user.active is False:
        flash("Ce compte utilisateur est désactivé.", "error")
        return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))

      find_role = user_datastore.find_role(role)
      if find_role is None:
        flash("Ce rôle n'existe pas.", "error")
        return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))

      g.current_user.name = name
      g.current_user.phone = phone

      for existing_role in list(g.current_user.roles):
        user_datastore.remove_role_from_user(g.current_user, existing_role)

      user_datastore.add_role_to_user(g.current_user, find_role)

      db.session.commit()
      flash(f"{g.current_user.email} a été mis à jour avec succès !", "success")
      return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))
    else:
      for _, errors in update_user_form.errors.items():
        for error in errors:
          flash(error, "error")
      return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))

  return render_template(
    "main/user_edit.html",
    user=g.current_user,
    update_user_form=update_user_form,
    activate_user_form=activate_user_form,
    deactivate_user_form=deactivate_user_form,
    delete_user_form=delete_user_form,
  )


@users_bp.route("/<int:user_id>/activate", methods=["POST"])
@auth_required()
@roles_accepted("admin")
def activate_user():
  activate_user_form = ActivateUserForm()

  if activate_user_form.validate_on_submit():
    admin_password = activate_user_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("stores.users.user_edit", user_id=g.current_user.id))

    user_datastore.activate_user(g.current_user)

    db.session.commit()
    flash(f"{g.current_user.email} a été activé avec succès !", "success")
    return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))
  else:
    for _, errors in activate_user_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))


@users_bp.route("/<int:user_id>/deactivate", methods=["POST"])
@auth_required()
@roles_accepted("admin")
def deactivate_user():
  deactivate_user_form = DeactivateUserForm()

  if deactivate_user_form.validate_on_submit():
    admin_password = deactivate_user_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))

    user_datastore.deactivate_user(g.current_user)

    db.session.commit()
    return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))
  else:
    for _, errors in deactivate_user_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))


@users_bp.route("/<int:user_id>/delete", methods=["POST"])
@auth_required()
@roles_accepted("admin")
def delete_user():
  delete_user_form = DeleteUserForm()

  if delete_user_form.validate_on_submit():
    admin_password = delete_user_form.password.data

    if not verify_password(admin_password, current_user.password):
      flash("Votre mot de passe est incorrect.", "error")
      return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))

    user_datastore.delete_user(g.current_user)

    db.session.commit()
    flash(f"{g.current_user.email} a été définitivement supprimé avec succès !", "success")
    return redirect(url_for("main.users.index"))
  else:
    for _, errors in delete_user_form.errors.items():
      for error in errors:
        flash(error, "error")
    return redirect(url_for("main.users.user_edit", user_id=g.current_user.id))
