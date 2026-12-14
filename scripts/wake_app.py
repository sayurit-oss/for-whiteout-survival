import os
import sys
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

APP_URLS = [
    url.strip()
    for url in os.environ.get("STREAMLIT_APP_URLS", "").split(",")
    if url.strip()
]

if not APP_URLS:
    print("STREAMLIT_APP_URLS が設定されていません。", file=sys.stderr)
    sys.exit(1)

WAKE_BUTTON_TEXT = "Yes, get this app back up!"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context()
    page = context.new_page()
    page.set_default_timeout(60000)

    for url in APP_URLS:
        print(f"=== チェック中: {url} ===")
        try:
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)

            button = page.get_by_role("button", name=WAKE_BUTTON_TEXT)
            if button.count() > 0 and button.first.is_visible():
                print("スリープ中を検知。復帰ボタンをクリックします...")
                button.first.click()
                # 復帰処理に30〜60秒かかることがあるため待機
                page.wait_for_timeout(45000)
                print("復帰リクエストを送信しました。")
            else:
                print("スリープ画面は表示されていません（起動中または読み込み中）。")
        except PlaywrightTimeoutError:
            print(f"タイムアウトしました: {url}", file=sys.stderr)
        except Exception as e:
            print(f"エラーが発生しました ({url}): {e}", file=sys.stderr)

    browser.close()
