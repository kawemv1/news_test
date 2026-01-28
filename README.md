# 📰 News Aggregator Bot

<div align="center">

**An intelligent Telegram bot that aggregates and summarizes tech & business news from Central Asian sources**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![aiogram](https://img.shields.io/badge/aiogram-3.10.0-green.svg)](https://docs.aiogram.dev/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## ✨ Features

- 🔍 **Multi-Source Aggregation** - Scrapes news from 12+ Central Asian tech and business websites
- 🤖 **AI-Powered Summaries** - Uses Google Gemini AI to generate concise summaries (max 20 words)
- 📅 **Daily Digest** - Automatically sends curated news digest at 7:00 AM daily
- 🚫 **Duplicate Detection** - Smart deduplication using URL hashing
- 📸 **Rich Media Support** - Sends news with images when available
- ⚡ **Async Performance** - Built with async/await for fast concurrent scraping
- 🎯 **Interactive Interface** - User-friendly keyboard buttons and commands

## 🎯 Supported News Sources

The bot aggregates news from the following sources:

- 🇰🇿 **Kazakhstan**: digitalbusiness.kz, the-tech.kz, bluescreen.kz, forbes.kz, kz.kursiv.media, weproject.media, profit.kz, astanahub.com
- 🇺🇿 **Uzbekistan**: spot.uz, outsource.gov.uz
- 🇰🇬 **Kyrgyzstan**: limon.kg
- 🇹🇯 **Tajikistan**: asiaplustj.info

## 🛠️ Tech Stack

- **Telegram Bot Framework**: [aiogram](https://docs.aiogram.dev/) 3.10.0
- **Web Scraping**: [aiohttp](https://docs.aiohttp.org/) + [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
- **AI Integration**: [Google Gemini](https://ai.google.dev/) (gemini-2.5-flash)
- **Scheduling**: [APScheduler](https://apscheduler.readthedocs.io/)
- **Database**: SQLite3
- **Environment Management**: python-dotenv

## 📋 Prerequisites

- Python 3.9 or higher
- Telegram Bot Token ([Get one from @BotFather](https://t.me/BotFather))
- Google Gemini API Key ([Get one here](https://ai.google.dev/))

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/kawemv1/news_test.git
cd news_test
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```env
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_ID=your_telegram_user_id_here
GEMINI_API_KEY=your_google_gemini_api_key_here
```

**⚠️ Important**: Never commit your `.env` file! It's already in `.gitignore`.

### 5. Initialize Database

The database will be created automatically on first run. No manual setup needed!

## 🎮 Usage

### Starting the Bot

```bash
python bot.py
```

### Bot Commands

- `/start` - Start the bot and get the main menu
- `/now` - Get 5 fresh news articles immediately
- **📥 Загрузить еще 5 новостей** - Load 5 more news articles (button)

### Daily Digest

The bot automatically sends a daily digest at **7:00 AM** (server time) containing 5 curated news articles with AI-generated summaries.

## 📁 Project Structure

```
news_test/
├── bot.py              # Main bot logic and handlers
├── scraper.py          # Web scraping module
├── ai_service.py       # AI summary generation
├── database.py         # SQLite database operations
├── requirements.txt    # Python dependencies
├── .env               # Environment variables (not in repo)
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## 🔧 Configuration

### Customizing News Sources

Edit `SOURCES` list in `scraper.py`:

```python
SOURCES = [
    "https://your-news-source.com",
    # Add more sources here
]
```

### Adjusting Scraping Selectors

Modify `SITE_CONFIGS` in `scraper.py` to customize CSS selectors for each website:

```python
SITE_CONFIGS = {
    "example.com": {
        "title": "h1.article-title",
        "date": "time.publish-date",
        "image": "img.featured-image"
    }
}
```

### Changing Schedule Time

Edit the cron schedule in `bot.py`:

```python
scheduler.add_job(send_digest_routine, 'cron', hour=7, minute=0)
```

## 🎨 Features in Detail

### Smart Deduplication
- Uses MD5 hashing of URLs to prevent duplicate news
- Stores processed articles in SQLite database
- Efficient lookup for fast duplicate detection

### Async Scraping
- Concurrent requests to multiple sources
- Semaphore-based rate limiting (max 10 concurrent requests)
- Graceful error handling for failed requests

### AI Summaries
- Generates concise 20-word summaries in Russian
- Uses Google Gemini 2.5 Flash model
- Fallback message if AI generation fails

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- [aiogram](https://docs.aiogram.dev/) - Modern Telegram Bot Framework
- [Google Gemini](https://ai.google.dev/) - AI-powered summaries
- All the news sources providing valuable content

## 📞 Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

<div align="center">

**Made with ❤️ for the Central Asian tech community**

⭐ Star this repo if you find it useful!

</div>
