# Weekly Shopping List and Recipe Planner

A simple, effective, and serverless web application built with **Streamlit** and **Deta Base** to manage your weekly dinner recipes and automatically generate a categorized shopping list.

## ✨ Features

- **Weekly Shopping List:** Create and manage a categorized shopping list tied to the current ISO week number.
- **Dynamic Item Removal:** Click any item on the list to instantly remove it.
- **Recipe Management:** Add new recipes, including ingredients and step-by-step instructions.
- **Active Recipe Selection:** Mark recipes as "This Week's Recipes" to plan your meals.
- **Smart Ingredient Addition (NEW):** Automatically add a recipe's ingredients to a **user-selected shopping list category** (e.g., add "Flour" to 'Carbs' instead of 'Snacks').
- **Copy Last Week:** Quickly duplicate last week’s shopping list to the current week (merges and avoids duplicates).
- **Serverless Backend:** Utilizes Deta Base for persistent, lightweight data storage.

## 🏗️ Architecture

The application follows a simple two-layer architecture:

1. **Frontend/UI Layer (`shopping_list.py`)** — Built entirely with Streamlit for an interactive web interface. Handles user input, navigation, and state management.
2. **Data Layer (`db.py`)** — Acts as the API wrapper for Deta Base. Contains all logic for creating, reading, updating, and deleting (CRUD) shopping lists and recipes.

## 🚀 Setup and Run the Application

### Prerequisites

1. **Python 3.8+**
2. **Deta Account:** Create a free account at https://deta.sh and generate a **Project Key** (API Key).

### Step 1: Clone the Repository

```bash
git clone https://github.com/dhananjaylab/Shopping-List.git
cd Shopping-List
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
# If you do not want to use requirements.txt, you can manually install:
# pip install streamlit deta streamlit-option-menu isoweek
```

### Step 3: Configure Secrets

Create the file `.streamlit/secrets.toml` with your Deta Project Key.

File: `.streamlit/secrets.toml`

```toml
# Replace with the actual key you obtained from Deta
DATA_KEY = "YOUR_DETA_PROJECT_KEY"
```

Note: The application uses `DATA_KEY` so ensure the environment name matches.

### Step 4: Run the Streamlit Application

```bash
streamlit run shopping_list.py
```

The application will launch in your default web browser at http://localhost:8501.

## 🗂️ Development Notes
- The `db.py` file now performs defensive checks and uses `st.secrets.get("DATA_KEY")`.
- All week-number keys are handled as strings to keep keys consistent between queries and updates.
- Adding ingredients to shopping list supports selecting the target category on the UI.
- The `copy_shopping_list(source_week, target_week)` function merges lists and avoids duplicate items.
 - The `db.py` file now performs defensive checks and uses `st.secrets.get("DATA_KEY")`.
 - When a network or Deta issue prevents fetching recipes, `db.py` will attempt to use cached recipes stored under `.cache/recipes_cache.json`, and the UI will display a helpful message to the user rather than raw error details.
 - All week-number keys are handled as strings to keep keys consistent between queries and updates.
 - Adding ingredients to shopping list supports selecting the target category on the UI.
 - The `copy_shopping_list(source_week, target_week)` function merges lists and avoids duplicate items.

## 💡 Tips & Troubleshooting
- If you see `Deta Key not found`, ensure `.streamlit/secrets.toml` exists and `DATA_KEY` is set.
- When running without a Deta key for local testing, the app will show warnings but still functions for local UI flows.

---

If you want additional functionality — e.g., recipe import/export, user auth, or offline storage — open an issue or a PR with the feature request.
