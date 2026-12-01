"""Buoi 4 - B4.1: Flaky clinic."""

from time import monotonic
from uuid import uuid4

import pytest
from playwright.sync_api import expect

from conftest import register_user, strong_password
from pages.home_page import HomePage


# Patient 1: Cho trang bao tim kiem xong roi moi doc ten san pham.
def test_patient1_search_hammer(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    home.search("hammer")
    expect(home.search_completed).to_be_attached(timeout=15000)

    names = home.product_names.all_inner_texts()
    assert names, "Khong co ket qua khi tim hammer"
    assert all("hammer" in name.lower() for name in names), names


# Patient 2: Cho tin hieu sap xep hoan tat cua chinh trang Toolshop.
def test_patient2_sort_price_desc(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    home.sort_by("price,desc")
    expect(home.sorting_completed).to_be_attached(timeout=15000)

    prices = home.prices()
    assert prices, "Danh sach gia rong sau khi sap xep"
    assert prices == sorted(prices, reverse=True), prices


# Patient 3: Moi test tu co gio hang rieng, ke ca khi chay voi -n 2.
@pytest.fixture
def cart_id(api):
    response = api.post("/carts")
    assert response.ok, response.text()

    new_cart_id = response.json().get("id")
    assert new_cart_id, response.text()
    return new_cart_id


def test_patient3_a_create_cart(cart_id):
    assert cart_id


def test_patient3_b_add_product_to_the_same_cart(api, cart_id):
    response = api.get("/products", params={"page": 1})
    assert response.ok, response.text()

    product = response.json()["data"][0]
    added = api.post(
        f"/carts/{cart_id}",
        data={"product_id": product["id"], "quantity": 1},
    )
    assert added.ok, added.text()


# Patient 4: Moi lan chay dung mot email moi.
def test_patient4_register_clinic_user(api):
    email = f"qa-clinic-{uuid4().hex}@example.com"
    response = register_user(api, email, strong_password())
    assert response.status == 201, response.text()


# Patient 5: Cho ca gia tri thanh truot va danh sach gia sau khi loc.
def test_patient5_price_slider_max_15(page):
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()

    slider = page.get_by_role("slider").nth(1)
    slider.focus()
    for _ in range(85):
        slider.press("ArrowLeft")

    expect(slider).to_have_attribute("aria-valuenow", "15")

    # Thanh truot co the da ve 15 trong khi luoi van hien ket qua cu.
    # Doc qua cung page object ma bai tap dung, den khi du lieu dat dieu kien.
    deadline = monotonic() + 15
    prices = home.prices()
    while not (prices and all(price <= 15 for price in prices)):
        if monotonic() >= deadline:
            pytest.fail(f"Thanh truot da ve 15 nhung gia hien thi van la {prices}")
        prices = home.prices()