from flask import Flask, render_template
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options
import time

app = Flask(__name__)

def get_latest_power_lottery():
    """
    使用 Selenium + BeautifulSoup 抓台灣彩券網站的威力彩號碼。
    回傳：(main_numbers, special_number)
    main_numbers 是前 6 顆號碼的 list
    special_number 是第二區號碼（第 7 顆）
    """
    # 這裡用官網首頁（跟附錄程式類似）
    url = "https://www.taiwanlottery.com/"

    # 設定 Chrome 無頭模式（不用開視窗）
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # 建立 driver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get(url)
        # 等待網頁載入（簡單版先用 sleep）
        time.sleep(2)   # 等待 JS

        soup = BeautifulSoup(driver.page_source, "html.parser")

        # 依照附錄範例：找所有 class="result-balls" 的 div
        result_balls = soup.find_all("div", class_="result-balls")
        # 這裡假設第 2 個（index 1）是威力彩（跟附錄範例一致）
        result_ball = result_balls[1]

        ball_numbers = result_ball.find_all("div", class_="ball")
        # 前 6 顆是本區，最後一顆是第二區
        numbers = [b.text.strip() for b in ball_numbers]

        main_numbers = numbers[0:6]
        special_number = numbers[6]

        return main_numbers, special_number

    except Exception as e:
        # 發生錯誤就往外丟，讓 Flask route 處理
        raise RuntimeError(f"抓取彩券號碼失敗：{e}")

    finally:
        driver.quit()


# 先用最簡單方式顯示
# @app.route("/")
# def index():
#     try:
#         main_numbers, special = get_latest_power_lottery()
#         # 先用最簡單方式顯示
#         return f"威力彩號碼：{' '.join(main_numbers)}，第二區：{special}"
#     except Exception as e:
#         return f"發生錯誤：{e}"

@app.route("/")
def index():
    try:
        main_numbers, special = get_latest_power_lottery()
        return render_template(
            "lottery.html",
            main_numbers=main_numbers,
            special=special
        )
    except Exception as e:
        # 若失敗就顯示錯誤訊息
        return render_template("lottery.html", error=str(e))

if __name__ == "__main__":
    app.run(debug=True)