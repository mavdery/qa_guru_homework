
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By


class TestTextBox:
    URL = "https://qa-guru.github.io/one-page-form/text-box.html"

    FULL_NAME_FIELD = (By.ID, "userName")
    EMAIL_FIELD = (By.ID, "userEmail")
    CURRENT_ADDRESS_FIELD = (By.ID, "currentAddress")
    PERMANENT_ADDRESS_FIELD = (By.ID, "permanentAddress")
    SUBMIT_BUTTON = (By.ID, "submit")

    RESULT_BOX = (By.ID, "output")
    RESULT_NAME = (By.ID, "name")
    RESULT_EMAIL = (By.ID, "email")
    RESULT_CURRENT_ADDRESS = (By.ID, "currentAddress")
    RESULT_PERMANENT_ADDRESS = (By.ID, "permanentAddress")

    # Подготовка и закрытие браузера
    @pytest.fixture(scope="function", autouse=True)
    def setup(self):
        self.driver = webdriver.Chrome()

        try:
            self.driver.get(self.URL)
            self.driver.maximize_window()
            yield
        finally:
            self.driver.quit()

    # Заполнение полей
    def full_name_field(self, full_name):
        self.driver.find_element(
            *self.FULL_NAME_FIELD
        ).send_keys(full_name)

    def email_field(self, email):
        self.driver.find_element(
            *self.EMAIL_FIELD
        ).send_keys(email)

    def current_address_field(self, current_address):
        self.driver.find_element(
            *self.CURRENT_ADDRESS_FIELD
        ).send_keys(current_address)

    def permanent_address_field(self, permanent_address):
        self.driver.find_element(
            *self.PERMANENT_ADDRESS_FIELD
        ).send_keys(permanent_address)

    # Отправка формы
    def submit_button(self):
        self.driver.find_element(*self.SUBMIT_BUTTON).click()

    # Получение результатов
    def result_box(self):
        return self.driver.find_element(*self.RESULT_BOX)

    def result_box_name(self):
        return self.result_box().find_element(
            *self.RESULT_NAME
        ).text

    def result_box_email(self):
        return self.result_box().find_element(
            *self.RESULT_EMAIL
        ).text

    def result_box_current_address(self):
        return self.result_box().find_element(
            *self.RESULT_CURRENT_ADDRESS
        ).text

    def result_box_permanent_address(self):
        return self.result_box().find_element(
            *self.RESULT_PERMANENT_ADDRESS
        ).text

    # Корректное заполнение всех полей
    def test_valid_full_data(self):
        full_name = "Олег Гело"
        email = "oleg@example.com"
        current_address = "тут. Адрес, 17"
        permanent_address = "там. Тоже Адрес, 19"

        self.full_name_field(full_name)
        self.email_field(email)
        self.current_address_field(current_address)
        self.permanent_address_field(permanent_address)
        self.submit_button()

        assert full_name in self.result_box_name()
        assert email in self.result_box_email()
        assert current_address in self.result_box_current_address()
        assert permanent_address in self.result_box_permanent_address()

    # Некорректный email
    @pytest.mark.parametrize("email", [
        "@nrt",
        "dot@"
    ])
    def test_invalid_email(self, email):
        self.email_field(email)
        self.submit_button()

        assert self.result_box().text == ""

    # Ввод различных значений в поле Full Name
    @pytest.mark.parametrize("full_name", [
        "A" * 5000,
        "!@#$%^&*()_+{}|:<>?~`",
        "' OR '1'='1'; DROP TABLE users;--",
        '\'{"admin": true, "role": "root"}\''
    ], ids=[
        "long_name",
        "special_characters",
        "sql_string",
        "json_string"
    ])
    def test_full_name(self, full_name):
        self.full_name_field(full_name)
        self.submit_button()

        assert full_name in self.result_box_name()