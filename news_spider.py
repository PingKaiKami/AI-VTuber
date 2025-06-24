import requests
from bs4 import BeautifulSoup
import re

def get_news(idx, unique_id):
    # === 1. 爬作者頁面，抓所有文章連結 ===
    author_url = "https://www.thenewslens.com/author/bbc"
    headers = {"User-Agent": "Mozilla/5.0"}

    res = requests.get(author_url, headers=headers)
    soup = BeautifulSoup(res.text, "html.parser")

    sections = soup.find_all("section", class_="item-wrapper list-item")
    article_links = []

    for sec in sections:
        a_tag = sec.find("a", href=True)
        if a_tag:
            href = a_tag['href']
            # 確保是完整文章連結（含 /article/）
            if "/article/" in href:
                article_links.append(href)

    # 移除重複 + 統一網址格式（加上完整網址）
    article_links = list(set(article_links))
    article_links = [
        link if link.startswith("http") else "https://www.thenewslens.com" + link
        for link in article_links
    ]

    # === 2. 依照 /article/ID 的數字大小排序（大到小） ===
    sorted_links = sorted(
        article_links,
        key=lambda url: int(re.search(r"/article/(\d+)", url).group(1)),
        reverse=True
    )

    # === 3. 取最大 ID 的文章，爬內文 ===
    target_url = sorted_links[idx % len(sorted_links)]
    res = requests.get(target_url, headers=headers)
    soup = BeautifulSoup(res.text, "html.parser")
    match = re.search(r'/article/(\d+)', target_url)
    if match:
        article_id = match.group(1)
        article_section_id = f"article-content-{article_id}"
        article_section = soup.find("section", id=article_section_id)
    else:
        print("❌ 無法解析文章 ID，網址為：", target_url)
        return False, None

    # 如果有找到該 section，處理其中所有段落
    if article_section:
        # 抓出所有段落文字（p 標籤，且 class=ck-section）
        paragraphs = article_section.find_all("p", class_="ck-section")
        
        article_text = []
        for p in paragraphs:
            text = p.get_text(strip=True)
            if text:
                article_text.append(text)

        # 轉為單一段落
        full_article = "\n".join(article_text)
        output_path = f"./text/output_{unique_id}.txt"
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(full_article)
        return True, output_path
    else:
        print("❌ 找不到文章內容 section")
        return False, None

if __name__ == "__main__":
    get_news(2, "123")