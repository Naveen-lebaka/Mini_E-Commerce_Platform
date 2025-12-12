def register_blueprints(app):
    from .products import products_bp
    from .cart import cart_bp
    from .orders import orders_bp
    from .users import users_bp

    app.register_blueprint(products_bp, url_prefix="/products")
    app.register_blueprint(cart_bp, url_prefix="/cart")
    app.register_blueprint(orders_bp, url_prefix="/orders")
    app.register_blueprint(users_bp, url_prefix="/users")
