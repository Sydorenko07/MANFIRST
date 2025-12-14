from newsapi import NewsApiClient
from datetime import datetime, timedelta

newsapi = NewsApiClient(api_key="0b2a34ab83684f33bee0da07d360d363")

date_to = datetime.today().strftime("%Y-%m-%d")
date_from = (datetime.today() - timedelta(days=1)).strftime("%Y-%m-%d")

categories = {
    "трамп": ["Trump", "Donald Trump", "Eric Trump"],
    "криптовалюта": ["crypto", "bitcoin", "ethereum", "altcoins", "blockchain"],
    "трейдинг": ["trading", "technical analysis", "indicators", "price action"],
    "технології": ["technology", "AI", "software", "computing"],
    "форекс": ["forex", "FX", "currency market"],
    "акції": ["stocks", "stock market", "Nasdaq", "S&P 500", "Dow Jones"]
}


def get_news(keywords):
    query = " OR ".join(keywords)

    result = newsapi.get_everything(
        q=query,
        language="en",
        from_param=date_from,
        to=date_to,
        sort_by="relevancy",
        page_size=20
    )
    return result["articles"]


def print_news():
    for category, keywords in categories.items():
        print(f"\n========== {category.upper()} ==========\n")

        articles = get_news(keywords)

        if len(articles) == 0:
            print("Немає новин.\n")
            continue

        for art in articles:
            print("•", art["title"])


if __name__ == "__main__":
    print_news()
