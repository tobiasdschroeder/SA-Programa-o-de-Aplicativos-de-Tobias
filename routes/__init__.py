"""Registro central dos blueprints da aplicação.

Este módulo apenas organiza quais conjuntos de rotas serão anexados à instância Flask.
"""

from .auth import auth_bp
from .dashboard import dashboard_bp
from .pacientes import pacientes_bp


def register_routes(app):
    # Bloco: integração dos três grupos de URLs em uma única aplicação Flask.
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(pacientes_bp)
