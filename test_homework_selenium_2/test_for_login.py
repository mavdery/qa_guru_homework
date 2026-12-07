import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec


class TestLoginForm:
    URL = "https://qa-guru.github.io/one-page-form/login.html"

    LOGIN_FIELD = (By.ID, "login-input")
    PASSWORD_FIELD = (By.ID, "password-input")
    LOGIN_BUTTON = (By.ID, "submit-button")
    LOGOUT_BUTTON = (By.ID, "logout-button")
    WELCOME_MESSAGE = (By.ID, "welcome-message")
    ERROR_MESSAGE = (By.ID, "error-message")
# Фикстура
    @pytest.fixture(scope="function", autouse=True)
    def setup(self):
        self.driver = webdriver.Chrome()
        self.driver.get(self.URL)
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, 5)
        yield
        self.driver.quit()
# Инпут логин
    def field_login(self, login):
        self.driver.find_element(*self.LOGIN_FIELD).send_keys(login)
# Инпут пароль
    def field_password(self, password):
        self.driver.find_element(*self.PASSWORD_FIELD).send_keys(password)
# Кнопка авторизации
    def login_button(self):
        self.driver.find_element(*self.LOGIN_BUTTON).click()
# Кнопка выхода из аккаунта
    def logout_button(self):
        self.driver.find_element(*self.LOGOUT_BUTTON).click()
# Текст приветствия
    def welcome_message_text(self):
        self.wait.until(ec.visibility_of_element_located(self.WELCOME_MESSAGE))
        return self.driver.find_element(*self.WELCOME_MESSAGE).text
# Текст ошибки
    def error_message_text(self):
        self.wait.until(ec.visibility_of_element_located(self.ERROR_MESSAGE))
        return self.driver.find_element(*self.ERROR_MESSAGE).text
# Параметры для теста test_valid_data_login (вход в систему)
    @pytest.mark.parametrize("login, password, expected", [
        ("user1", "password1", f"Welcome, user1!")
    ])
    def test_valid_data_login(self, login, password, expected):
        self.field_login(login)
        self.field_password(password)
        self.login_button()
        assert self.welcome_message_text() == expected
# Параметры для теста test_invalid_login (неправильный пароль)
    @pytest.mark.parametrize("login, password, expected", [
        ("user2", "password1", "Wrong login or password"),
        ("user1", "password2", "Wrong login or password"),
    ])
    def test_invalid_login(self, login, password, expected):
        self.field_login(login)
        self.field_password(password)
        self.login_button()

        assert self.error_message_text() == expected
# Пустой тест без данных
    def test_empty_fields(self):
        self.login_button()
        assert self.error_message_text() == "Login and password are required (minimum 3 and 6 characters)"
# Тест неверный пароль
    def test_invalid_password(self):
        login = "user1"
        password = "password2"

        self.field_login(login)
        self.field_password(password)
        self.login_button()

        assert self.error_message_text() == "Wrong login or password"

# Тест пустой логин
    def test_empty_login(self):
        password = "password2"

        self.field_password(password)
        self.login_button()

        assert self.error_message_text() == "Login is required (minimum 3 characters)"

# Тест пустой пароль
    def test_empty_password(self):
        login = "user1"

        self.field_login(login)
        self.login_button()

        assert self.error_message_text() == "Password is required (minimum 6 characters)"

# Параметры для теста test_invalid_login (неправильный пароль)
    @pytest.mark.parametrize("login, password, expected", [
        ("!@#$%^&*()_+{}|:<>?~`", "!@#$%^&*()_+{}|:<>?~`", "Wrong login or password"),
        ("' OR '1'='1'; DROP TABLE users;--", "' OR '1'='1'; DROP TABLE users;--",
         "Wrong login or password"),
        ("\'{\"admin\": true, \"role\": \"root\"}\'",
         "\'{\"admin\": true, \"role\": \"root\"}\'", "Wrong login or password"),
    ])
    def test_invalid_data(self, login, password, expected):
        self.field_login(login)
        self.field_password(password)
        self.login_button()

        assert self.error_message_text() == expected