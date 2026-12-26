from flask import Flask
from flask_security import SQLAlchemyUserDatastore, hash_password
from flask_security.models import fsqla_v4 as fsqla
from .config import Config
from .extensions import *
from sqlalchemy import select

def create_app():
  app = Flask(__name__)
  app.config.from_object(Config)

  db.init_app(app)
  migrate.init_app(app, db)
  babel.init_app(app, locale_selector=lambda: "fr")

  fsqla.FsModels.set_db_info(
    db,
    user_table_name="users",
    role_table_name="roles",
  )
  
  from .models import User, Role, Store

  user_datastore = SQLAlchemyUserDatastore(db, User, Role)
  security.init_app(app, user_datastore)

  from app.blueprints.main import main_bp
  from app.blueprints.main.users import users_bp

  from app.blueprints.store import store_bp
  from app.blueprints.store.products import products_bp
  from app.blueprints.store.categories import categories_bp
  from app.blueprints.store.suppliers import suppliers_bp
  from app.blueprints.store.stock_movements import movements_bp
  from app.blueprints.store.settings import settings_bp

  store_bp.register_blueprint(products_bp, url_prefix="/products")
  store_bp.register_blueprint(categories_bp, url_prefix="/categories")
  store_bp.register_blueprint(suppliers_bp, url_prefix="/suppliers")
  store_bp.register_blueprint(movements_bp, url_prefix="/movements")
  store_bp.register_blueprint(settings_bp, url_prefix="/settings")

  main_bp.register_blueprint(users_bp, url_prefix="/users")

  app.register_blueprint(main_bp)
  app.register_blueprint(store_bp)

  with app.app_context():
    db.create_all()

    # Création d'un utilisateur Admin par défaut
    user_admin_email = "admin@default.com"
    user_admin_password = "admin"

    user_admin = user_datastore.find_user(email=user_admin_email)
    
    admin_role = user_datastore.find_or_create_role(name="admin")
    user_datastore.find_or_create_role(name="superviseur")
    user_datastore.find_or_create_role(name="vendeur")

    if user_admin is None:
      user_admin = user_datastore.create_user(
        name="Admin",
        email=user_admin_email,
        password=hash_password(user_admin_password),
      )
      db.session.commit()

    if not user_admin.has_role("admin"):
      user_datastore.add_role_to_user(user_admin, admin_role)

    # Création d'une boutique par défaut
    existing_store = db.session.scalars(select(Store.id).limit(1)).first()
    if existing_store is None:
      new_store = Store(name="Ma Boutique")
      db.session.add(new_store)
      db.session.commit()

    db.session.commit()

  return app
