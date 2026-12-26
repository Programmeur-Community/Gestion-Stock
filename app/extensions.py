from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_security import Security
from flask_babel import Babel

from .base import Base

db = SQLAlchemy(model_class=Base)
migrate = Migrate()
security = Security()
babel = Babel()
