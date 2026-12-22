# 🌱 EcoTrack – Environmental Sustainability Dashboard

EcoTrack is a web-based environmental monitoring application developed using Python and Streamlit. It helps users track their environmental impact by monitoring transportation emissions, electricity consumption, water usage, and waste generation.

The application provides an interactive dashboard to understand personal sustainability activities and encourage eco-friendly habits.

## 🚀 Features

- **User Authentication:** Secure user registration and login using Supabase Authentication.
- **Dashboard:** View environmental impact through key metrics.
- **Transport Tracker:** Record transportation activities and calculate carbon emissions.
- **Electricity Tracker:** Monitor electricity consumption and related emissions.
- **Water Tracker:** Record and monitor water consumption.
- **Waste Management:** Track waste generation by category.
- **History Pages:** View previously saved records for each category.
- **Waste Analytics:** Visualize waste-related information.
- **Analytics Dashboard:** View record summaries and interactive charts.
- **My Profile:** View account information and personal sustainability activity.
- **Multi-user Support:** Keep users' records separated using Supabase Row Level Security.
- **Cloud Deployment:** Access the application online through Streamlit Community Cloud.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Web application interface |
| Supabase | Database and authentication |
| PostgreSQL | Cloud database |
| Pandas | Data handling |
| Plotly | Interactive charts |
| GitHub | Version control and source code hosting |

## 📂 Project Structure

```text
Ecotrack/
│
├── app.py
├── supabase_client.py
├── requirements.txt
├── .gitignore
├── .env
│
└── database/
    └── db.py
```

## ⚙️ Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Navigate to the project folder:

```bash
cd Ecotrack
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure your Supabase credentials in a local `.env` file:

```text
SUPABASE_URL=your_supabase_project_url
SUPABASE_PUBLISHABLE_KEY=your_supabase_publishable_key
```

5. Run the application:

```bash
streamlit run app.py
```

## ☁️ Deployment

EcoTrack is deployed using Streamlit Community Cloud and uses Supabase for cloud authentication and data storage.

## 🔐 Security

- Supabase Authentication handles user login and registration.
- Row Level Security (RLS) policies restrict access to each user's records.
- Credentials are stored outside the source code.
- The `.env` file is excluded from GitHub.

## 🎯 Project Objective

The main objective of EcoTrack is to help individuals understand their environmental footprint, monitor daily resource consumption, and make more sustainable lifestyle choices.
## 📸 Application Screenshot

![EcoTrack Dashboard](dashboard.png)
## 🚀 Live Demo

[Open EcoTrack Application](https://ecotrack-8uccwbnv7evpasdn4gpwev.streamlit.app)

## 👩‍💻 Developed By

**Mahalakshmi Murugan**

B.Tech – Computer Science and Engineering

**Project:** EcoTrack – Environmental Sustainability Dashboard

---

🌍 *Track your impact. Make greener choices. Build a sustainable future.*
