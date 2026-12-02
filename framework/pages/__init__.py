"""Page Object Model: one class per screen of SauceDemo."""
from framework.pages.base_page import BasePage
from framework.pages.cart_page import CartPage
from framework.pages.checkout_complete_page import CheckoutCompletePage
from framework.pages.checkout_information_page import CheckoutInformationPage
from framework.pages.checkout_overview_page import CheckoutOverviewPage
from framework.pages.components.header_component import HeaderComponent
from framework.pages.login_page import LoginPage
from framework.pages.product_details_page import ProductDetailsPage
from framework.pages.products_page import ProductsPage

__all__ = [
    "BasePage", "CartPage", "CheckoutCompletePage", "CheckoutInformationPage",
    "CheckoutOverviewPage", "HeaderComponent", "LoginPage", "ProductDetailsPage", "ProductsPage",
]
