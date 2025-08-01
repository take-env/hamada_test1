import os

from dotenv import load_dotenv
from selenium.webdriver import Chrome
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait
from webdriver_manager.chrome import ChromeDriverManager

load_dotenv()

# ChromeDriverのバージョンを指定する
CHROME_DRIVER_VERSION = os.getenv("CHROME_DRIVER_VERSION")


def define_webdriver(save_dir: str) -> Chrome:
    """WebDriverを定義し、ヘッドレスモードで動作するように設定

    Keyword arguments:
    save_dir -- ダウンロードファイルの保存ディレクトリ
    Return: WebDriverオブジェクト
    """
    # Chromeのオプションを設定
    chrome_options = Options()
    prefs = {
        "download.default_directory": save_dir,  # ダウンロードファイルの保存場所
        "plugins.always_open_pdf_externally": True,  # PDFをブラウザ内で開かずに直接ダウンロード
    }
    chrome_options.add_experimental_option("prefs", prefs)
    chrome_options.add_argument("--headless")  # ヘッドレスモードを有効化
    chrome_options.add_argument("--no-sandbox")  # Sandboxプロセスを無効化
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")  # ウィンドウサイズを設定
    chrome_options.add_argument("--disable-extensions")  # 拡張機能を無効化

    webdriver_path = ChromeDriverManager(driver_version=CHROME_DRIVER_VERSION).install()

    if os.path.splitext(webdriver_path)[0].endswith("THIRD_PARTY_NOTICES"):
        webdriver_dir_path = os.path.dirname(webdriver_path)
        webdriver_path = os.path.join(webdriver_dir_path, "chromedriver")

    print(f"{webdriver_path=}")

    service = Service(executable_path=webdriver_path)
    driver = Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(60)  # 60秒に設定
    return driver


def change_download_directory(driver: Chrome, new_dir: str):
    """既存のWebDriverでダウンロードディレクトリを動的に変更

    Keyword arguments:
    driver -- 既存のWebDriverオブジェクト
    new_dir -- 新しいダウンロードファイルの保存ディレクトリ
    Return: なし
    """
    # JavaScriptを使用してダウンロードディレクトリを変更
    driver.execute_cdp_cmd(
        "Page.setDownloadBehavior", {"behavior": "allow", "downloadPath": new_dir}
    )
    print("==============================================")
    print(f"ダウンロードディレクトリを{new_dir}に変更しました")
    print("==============================================")


def click_element(driver: Chrome, xpath: str) -> None:
    """要素をクリックする"""
    WebDriverWait(driver, 20).until(EC.element_to_be_clickable((By.XPATH, xpath)))
    element = driver.find_element(By.XPATH, xpath)
    print(f"{element.text=}をクリック")
    element.click()


def strict_select_option_by_text(driver: Chrome, xpath: str, text: str) -> None:
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    selector = driver.find_element(By.XPATH, xpath)
    select = Select(selector)
    options = select.options

    # 各オプションをチェックし、テキストが一致するものを選択
    for option in options:
        if text == option.text:
            option.click()
            return


def select_option_by_text(driver: Chrome, xpath: str, text: str) -> None:
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    selector = driver.find_element(By.XPATH, xpath)
    select = Select(selector)
    options = select.options

    # 各オプションをチェックし、テキストが一致するものを選択
    for option in options:
        if text in option.text:
            option.click()
            return


def select_option_first(driver: Chrome, xpath: str) -> None:
    """プルダウンの上から一つ目のオプションを選択するメソッド"""
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    # プルダウン要素を取得
    selector = driver.find_element(By.XPATH, xpath)
    select = Select(selector)

    # プルダウンの上から一つ目のオプションを選択
    select.select_by_index(1)


def select_option(driver: Chrome, xpath: str, value: str) -> None:
    """プルダウンを選択する"""
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    selector = driver.find_element(By.XPATH, xpath)
    select = Select(selector)
    select.select_by_value(value)


def send_keys(driver: Chrome, xpath: str, keys: str) -> None:
    """inputやtextareaに対して文字を入力する"""
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    element = driver.find_element(By.XPATH, xpath)
    element.clear()
    element.send_keys(keys)


def send_keys_by_javascript(driver: Chrome, xpath: str, keys: str) -> None:
    # 要素が存在するまで待機
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))

    # 要素を特定
    element = driver.find_element(By.XPATH, xpath)

    # JavaScriptを使用して値を設定
    driver.execute_script("arguments[0].value = arguments[1];", element, keys)

    # 必要であればblurイベントをトリガー
    driver.execute_script("arguments[0].blur();", element)


def click_by_js_function(driver: Chrome, xpath: str) -> None:
    WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.XPATH, xpath)))
    element = driver.find_element(By.XPATH, xpath)

    # JavaScriptを使って要素をクリック
    driver.execute_script("arguments[0].click();", element)


def is_element_clickable(driver, locator):
    """
    要素がクリック可能かどうかを判定する関数

    Keyword arguments:
    driver -- WebDriverインスタンス
    locator -- 要素を特定するためのロケーター (例: (By.ID, "element_id"))

    Return: 要素がクリック可能ならTrue、そうでなければFalse
    """
    try:
        # 要素がクリック可能になるまで待機
        WebDriverWait(driver, 20).until(EC.element_to_be_clickable(locator))
        return True
    except:
        return False
