from jinja2 import Environment
from models import Author


class PagesController:
    """
    Контроллер представлений: рендерит HTML-шаблоны через Jinja2.
    """

    def __init__(self, env: Environment, app_name: str, author: Author):
        self.env = env
        self.app_name = app_name
        self.author = author

        self.template_index = env.get_template("index.html")
        self.template_currencies = env.get_template("currencies.html")
        self.template_users = env.get_template("users.html")
        self.template_user = env.get_template("user.html")

    def render_index(self, navigation, currencies):
        return self.template_index.render(
            myapp=self.app_name,
            author_name=self.author.name,
            group=self.author.group,
            navigation=navigation,
            currencies=currencies,
        )

    def render_currencies(self, currencies, message: str | None = None):
        return self.template_currencies.render(
            myapp=self.app_name,
            currencies=currencies,
            message=message,
        )

    def render_users(self, users):
        return self.template_users.render(
            myapp=self.app_name,
            users=users,
        )

    def render_user(self, user, subscriptions, all_currencies):
        return self.template_user.render(
            myapp=self.app_name,
            user=user,
            subscriptions=subscriptions,
            currencies=all_currencies,
        )
