from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import sys

def test_traveloka_stable(from_city, to_city, depart_aria_label, cabin_class="Phổ thông", adult_add=1, headless=False):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")  # headless mới ổn định hơn
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    # --- giả lập người dùng ---
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    wait = WebDriverWait(driver, 360)

    try:
        # Mở trang Traveloka Flight
        driver.get("https://www.traveloka.com/vi-vn/flight")

        # --- CAPTCHA check ---
        try:
            small_wait = WebDriverWait(driver, 5)
            small_wait.until(EC.presence_of_element_located((By.TAG_NAME, "awswaf-captcha")))
            print("Phát hiện CAPTCHA. Giải CAPTCHA trong trình duyệt và nhấn Enter để tiếp tục...")
            input()
        except:
            pass

        # --- Điểm khởi hành ---
        from_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[data-testid='airport-input-departure']")))
        from_input.clear()
        from_input.send_keys(from_city)
        time.sleep(1)
        from_input.send_keys("\n")

        # --- Điểm đến ---
        to_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[data-testid='airport-input-destination']")))
        to_input.clear()
        to_input.send_keys(to_city)
        time.sleep(1)
        to_input.send_keys("\n")

        # --- Ngày đi ---
        depart_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "input[data-testid='departure-date-input']")))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", depart_input)
        driver.execute_script("arguments[0].click();", depart_input)  # click an toàn

        # Chọn ngày theo aria-label
        date_xpath = f"//div[@aria-label='{depart_aria_label}']"
        date_element = wait.until(EC.element_to_be_clickable((By.XPATH, date_xpath)))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", date_element)
        driver.execute_script("arguments[0].click();", date_element)

        # --- Hành khách ---
        passenger_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[data-testid^='passengers-overlay']")))
        passenger_input.click()
        time.sleep(1)
        # --- cập nhật số lượng người lớn ---
        adult_count_div = driver.find_element(By.CSS_SELECTOR, "div[data-testid='passengers-overlay-adult'] div.css-1dbjc4n.r-1awozwy.r-5j04e9")
        current_adult = int(adult_count_div.text)
        plus_adult_btn = driver.find_element(By.CSS_SELECTOR, "div[data-testid='passengers-overlay-adult-pax-row-plus-button']")
        for _ in range(adult_add):
            plus_adult_btn.click()
            time.sleep(0.5)
        print(f"Người lớn hiện tại: {current_adult} → {current_adult + adult_add}")

        # --- Chọn cabin class ---
        cabin_dropdown = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "div[data-testid='cabin-class-selector']")))
        cabin_dropdown.click()
        option_xpath = f"//div[text()='{cabin_class}']"
        cabin_option = wait.until(EC.element_to_be_clickable((By.XPATH, option_xpath)))
        driver.execute_script("arguments[0].click();", cabin_option)
        time.sleep(0.5)

        # --- Tìm kiếm ---
        search_btn = wait.until(EC.element_to_be_clickable((By.XPATH, "//button[.//svg[@data-id='IcSystemSearch']]")))
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", search_btn)
        driver.execute_script("arguments[0].click();", search_btn)

        # --- Chờ kết quả ---
        try:
            results_wait = WebDriverWait(driver, 30)
            results_wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='flight-card'], div[class*='flightCard']")))
            flights = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='flight-card']")
            if not flights:
                flights = driver.find_elements(By.CSS_SELECTOR, "div[class*='flightCard']")
            print(f"Tìm thấy {len(flights)} chuyến bay.")
            return True
        except:
            print("Không tìm thấy chuyến bay hoặc load kết quả quá lâu.")
            return False

    except Exception as ex:
        print(f"Test Error: {ex}")
        return False
    finally:
        time.sleep(3)
        driver.quit()


if __name__ == "__main__":
    FROM_CITY = "TP HCM (SGN)"
    TO_CITY = "Bangkok (BKKA)"
    DEPART_ARIA_LABEL = "Sat Oct 04 2025"
    CABIN_CLASS = "Phổ thông"
    ADULT_ADD = 1

    success = test_traveloka_stable(FROM_CITY, TO_CITY, DEPART_ARIA_LABEL, CABIN_CLASS, ADULT_ADD, headless=False)
    sys.exit(0 if success else 1)
