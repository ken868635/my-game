import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
import time

headers = {"User-Agent": "Mozilla/5.0"}

# =========================
# 1. TikTok线索入口
# =========================
def tiktok_intents():
    return [
        "steel coil supplier Vietnam",
        "stainless steel importer UAE",
        "steel sheet distributor Indonesia",
        "galvanized steel buyer Thailand",
        "steel trading company Dubai"
    ]


# =========================
# 2. 搜索引擎（稳定版）
# =========================
def search(query):
    url = f"https://duckduckgo.com/html/?q={query}"
    r = requests.get(url, headers=headers, timeout=10)
    soup = BeautifulSoup(r.text, "html.parser")
    return [a.get("href") for a in soup.select(".result__a")][:10]


# =========================
# 3. 提取联系方式
# =========================
def extract(text):
    email = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

    whatsapp = re.findall(r"\+?\d[\d\s\-]{8,15}", text)

    email = email[0] if email else ""

    wp = ""
    for w in whatsapp:
        w = w.replace(" ", "").replace("-", "")
        if 8 <= len(w) <= 15:
            wp = w
            break

    return email, wp


# =========================
# 4. 国家识别 + 意图识别（AI简化版）
# =========================
def analyze(text):
    t = text.lower()

    country = "Other"
    if "vietnam" in t:
        country = "Vietnam"
    elif "uae" in t or "dubai" in t:
        country = "UAE"
    elif "indonesia" in t:
        country = "Indonesia"
    elif "thailand" in t:
        country = "Thailand"

    # 意图强度（采购信号）
    intent = 1
    if "import" in t or "buyer" in t:
        intent += 2
    if "wholesale" in t or "distributor" in t:
        intent += 1

    return country, intent


# =========================
# 5. 客户评分系统（核心）
# =========================
def score(email, whatsapp, country, intent):
    s = 0

    if email:
        s += 2
    if whatsapp:
        s += 3

    if country in ["UAE", "Vietnam", "Indonesia"]:
        s += 2

    s += intent

    return s


# =========================
# 6. 开发信生成（终极版）
# =========================
def build_email(company, whatsapp):
    return f"""
Subject: Steel Coil Supply from China Factory

Dear {company},

We are a direct stainless steel manufacturer in China.

Products:
- Stainless Steel Coil
- Steel Plate
- Steel Pipe

Stable quality + competitive price + fast delivery.

If you have inquiry, we can quote immediately.

WhatsApp: {whatsapp}

Best regards
China Steel Team
"""


# =========================
# 7. 爬虫
# =========================
def crawl(url, source):
    try:
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")

        title = soup.title.text.strip() if soup.title else ""
        text = soup.get_text()

        email, whatsapp = extract(text)
        country, intent = analyze(text)

        company = title.split("|")[0].strip()

        return {
            "source": source,
            "company": company,
            "url": url,
            "email": email,
            "whatsapp": whatsapp,
            "country": country,
            "intent": intent,
            "score": score(email, whatsapp, country, intent),
            "email_template": build_email(company, whatsapp)
        }

    except:
        return None


# =========================
# 8. 主系统（终极版）
# =========================
def run():
    all_data = []

    keywords = tiktok_intents()

    print("\n🚀 V6终极系统启动：TikTok + 全球爬虫 + AI CRM")

    for kw in keywords:
        print("\n关键词：", kw)

        links = search(kw)

        for link in links:
            data = crawl(link, kw)

            if not data:
                continue

            if data["email"] or data["whatsapp"]:
                all_data.append(data)
                print("✔ 客户命中：", data["company"], data["country"])

            time.sleep(1.2)

    if not all_data:
        print("无客户")
        return

    df = pd.DataFrame(all_data)

    df = df.drop_duplicates(subset=["url"])
    df = df.sort_values(by="score", ascending=False)

    df.to_excel("steel_v6_crm.xlsx", index=False)

    print("\n🎉 终极CRM完成：steel_v6_crm.xlsx")
    print("客户数量：", len(df))


if __name__ == "__main__":
    run()