README · MD
# Health Wealth: Fitness & Health Dashboard
 
An interactive, mobile-friendly dashboard built with Python, SQL and Dash. It tracks lifting progress, daily activity, sleep and resting heart rate.
 
**Current version: v1.2.0** · [Live demo](https://fitness-health-dashboard.onrender.com/)
 
![Dashboard on desktop](screenshots/dashboard-desktop.png)
 
---
 
## Before and after

### Before (v1.0.0)

<details>
<summary><b>Show the original version</b></summary>

![Before 1](screenshots/before-1.png)
![Before 2](screenshots/before-2.png)
![Before 3](screenshots/before-3.png)
![Before 4](screenshots/before-4.png)
![Before 5](screenshots/before-5.png)
![Before 6](screenshots/before-6.png)

</details>

### After (v1.2.0)

![After 1](screenshots/after-1.png)
![After 2](screenshots/after-2.png)
![After 3](screenshots/after-3.png)
![After 4](screenshots/after-4.png)
![After 5](screenshots/after-5.png)
 
**Now works on mobile:**
 
<p align="center">
  <img src="screenshots/dashboard-mobile.png" alt="Dashboard on mobile" width="300">
</p>
 
<details>
<summary><b>See the full page</b></summary>
 
![Full dashboard](screenshots/dashboard-full.png)
 
</details>
 
---
 
## What's new in v1.2.0
 
This update is a full redesign of the interface:
 
- **New dark design** inspired by Apple Health, with one color per metric (training, steps, sleep, heart)
- **Works on mobile:** cards and charts adjust to the screen size and stack on phones
- **Organized into sections:** Lifting, Activity and Recovery
- **Clearer charts:** values shown on the bars, the top result highlighted, and months and days in calendar order
- **Styled dropdown filters** to match the dark theme
- **More accurate summary cards:** average daily steps is now calculated directly in SQL
- **Cleaner code:** all styling moved from Python into `assets/style.css`, with reusable helpers for cards and charts
 
---
 
## Built with
 
Python · Pandas · SQLite · SQL · Plotly · Dash · CSS · Render
 
---
 
## Run it locally
 
```bash
git clone https://github.com/lillyp9/fitness-health-dashboard.git
cd fitness-health-dashboard
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 scripts/database.py       # builds the database
python3 app.py
```
 
Then open **http://127.0.0.1:8050**.
 
---
 
## Versions
 
| Version | Changes |
|---|---|
| **v1.2.0** | Apple Health–inspired dark redesign, sections, clearer charts |
| **v1.1.0** | Styling moved to CSS, responsive layout, mobile support |
| **v1.0.0** | First version: summary cards, six charts, exercise and month filters |


Tableau version
**Tableau Dashboard** https://public.tableau.com/app/profile/lilly.perez2284/viz/FitnessHealthDashboard/Dashboard1#1

![Tableau](tableau.png)

What's next

More features are in development to make the dashboard more personal and goal-focused.


