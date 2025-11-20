from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
import pandas as pd
import time

# Konfigurasi WebDriver
chrome_options = Options()
chrome_options.add_argument("--headless")  # Mode tanpa UI
service = Service('/path/to/chromedriver')  # Ganti dengan path ChromeDriver
driver = webdriver.Chrome(service=service, options=chrome_options)

# URL Google Maps untuk pencarian perusahaan di Yogyakarta
url = "https://www.google.com/maps/search/companies+Yogyakarta"
driver.get(url)

# Tunggu halaman load dan hasil pencarian muncul
wait = WebDriverWait(driver, 10)
try:
    wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".Nv2PK")))
except TimeoutException:
    print("Hasil pencarian tidak ditemukan atau terlalu lama. Periksa URL atau koneksi.")
    driver.quit()
    exit()

# Temukan elemen hasil pencarian
companies = driver.find_elements(By.CSS_SELECTOR, ".Nv2PK .section-result")

# List untuk menyimpan data
company_data = []
no_urut = 1

for company in companies[:10]:  # Batasi ke 10 hasil untuk efisiensi
    try:
        # Ambil nama perusahaan dari hasil pencarian
        name_elem = company.find_element(By.CSS_SELECTOR, ".fontHeadlineSmall")
        name = name_elem.text if name_elem else "Tidak tersedia"

        # Klik item untuk membuka panel detail
        company.click()
        time.sleep(2)  # Tunggu panel detail load

        # Cek apakah ada website
        has_website = False
        try:
            website = driver.find_element(By.CSS_SELECTOR, "a[data-value='Website']")
            has_website = True
        except NoSuchElementException:
            pass

        # Jika tidak punya website, ambil nomor telepon
        if not has_website:
            try:
                phone_elem = driver.find_element(By.CSS_SELECTOR, "[data-item-id*='phone']")
                phone = phone_elem.text
            except NoSuchElementException:
                phone = "Tidak tersedia"

            # Tambahkan ke list
            company_data.append({
                'No': no_urut,
                'Nama Perusahaan': name,
                'No Telepon': phone
            })
            no_urut += 1

        # Kembali ke hasil pencarian jika perlu
        driver.execute_script("window.history.back()")
        time.sleep(1)

    except Exception as e:
        print(f"Error scraping item {no_urut}: {e}")

# Tutup browser
driver.quit()

# Buat tabel dengan pandas
df = pd.DataFrame(company_data)

# Tampilkan tabel
print("\nTabel Perusahaan Tanpa Website di Yogyakarta:")
if df.empty:
    print("Tidak ada data yang berhasil di-scrape.")
else:
    print(df.to_string(index=False))

# Simpan ke CSV (opsional)
df.to_csv('perusahaan_tanpa_website_yogyakarta.csv', index=False)
print("\nData telah disimpan ke 'perusahaan_tanpa_website_yogyakarta.csv'")