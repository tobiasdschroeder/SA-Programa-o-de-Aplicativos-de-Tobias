"""Registro dos blueprints da aplicação.

Centraliza o registro dos grupos de rotas da aplicação.

Cada blueprint encapsula um conjunto de URLs relacionadas ao mesmo recurso."""

from .auth import auth_bp
from .dashboard import dashboard_bp
from .pacientes import pacientes_bp


def register_routes(app):
    # Bloco: integração dos três grupos de URLs em uma única aplicação Flask.
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(pacientes_bp)
