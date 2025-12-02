#---PIP PACKAGES---#
import streamlit as st
from streamlit_option_menu import option_menu
from isoweek import Week


#---BUILT-IN PYTHON MODULES
from datetime import datetime, date, timedelta
import calendar
from pprint import pprint
import uuid


#---IMPORT THE DATABASE PYTHON FILE db.py---#
import db as db


#---STREAMLIT SETTINGS---#
page_title = "Weekly dinner and shopping app"
page_icon = ":pouch:"
layout = "centered"


#---STREAMLIT PAGE CONFIG---#
st.set_page_config(page_title=page_title, page_icon=page_icon, layout=layout)
st.title(f"{page_title} {page_icon}")


#---STREAMLIT CONFIG HIDE---#
hide_st_style = """<style>
                #MainMenu {visibility : hidden;}
                footer {visibility : hidden;}
                header {visibility : hidden;}
                </style>
                """
st.markdown(hide_st_style, unsafe_allow_html=True)


# --- Utilities ---
def safe_rerun():
    """Safely trigger Streamlit rerun, handling environments where the API name differs.

    Streamlit historically used 'experimental_rerun'. If it's not available, try 'rerun' or
    fall back to a session_state toggle as a no-op that causes reactive elements to update.
    """
    # Try calling the experimental rerun, fallback to other options.
    try:
        try:
            st.experimental_rerun()
            return
        except AttributeError:
            pass
        try:
            st.rerun()
            return
        except AttributeError:
            pass
        # Toggle a sentinel in session state to force an app re-evaluation
        st.session_state['_rerun_signal'] = not st.session_state.get('_rerun_signal', False)
    except Exception:
        # As a last fallback, set a toggling session value; this prevents exceptions from crashing the app
        st.session_state['_rerun_signal'] = not st.session_state.get('_rerun_signal', False)


#---PERIOD VALUES---#
today = date.today()
year, week_number_int, _ = today.isocalendar()
week = Week(year, week_number_int)
next_week = Week(year, week_number_int + 1)
week_number_str = str(week_number_int)  # Standardized to a string for DB
prev_week_date = today - timedelta(weeks=1)
_, prev_week_number, _ = prev_week_date.isocalendar()
prev_week_str = str(prev_week_number)


#---DICT AND LIST INIT---#
shopping_list = {
    "fruit_and_veg" : {"title" : "Fruit and Veggies", "items" : []},
    "meat_and_fish" : {"title" :"Fresh meat and fish", "items" : []},
    "housekeeping" : {"title" :"Housekeeping supplies", "items" : []},
    "carbs" : {"title" : "Potatoes, rice, pasta, etc", "items" : []},
    "snacks" : {"title" : "Snacks", "items" : []},
    "dairy" : {"title" : "Dairy", "items" : []},
    "personal_care" : {"title" : "Personal care", "items" : []},
    "pets" : {"title" : "Pets", "items" : []},
    "beverages" : {"title" : "Beverages", "items" : []},
    "spices_and_cond" : {"title" : "Spices and condiments", "items" : []},
    "frozen" : {"title" : "Frozen", "items" : []}
    }


key_dict = {
    'fruit_and_veg': [],
    'meat_and_fish': [],
    'housekeeping': [],
    'carbs': [],
    'snacks': [],
    'dairy': [],
    'personal_care': [],
    'pets': [],
    'beverages': [],
    'spices_and_cond': [],
    'frozen': []
    }


ingredients_dict = {
    }


instructions_dict = {
    }


#---NAV BARS---#
nav_menu = option_menu(
    menu_title = None,
    options = ["Current Week", "Weekly recipes"],
    icons = ["list-task", "cup-straw" ],
    orientation = "horizontal"
)


#---SHOPPING LIST TAB---#
if nav_menu == "Current Week":
    """code block for the shopping list tab"""
   
    st.header(f"Thursday {week.thursday()} to Wednesday {next_week.wednesday()}")
    col1, col2 = st.columns([4,4], gap = "medium")


    with col1:
        st.caption(f"Please enter items, separated by commas")
        with st.form("shopping_entry_form", clear_on_submit=True):
                       
            for k, value in shopping_list.items():
                st.text_input(f"{shopping_list[k]['title']}:", key=k)
            "---"
           
            submitted = st.form_submit_button("Save shopping list items", type = "primary")    
            if submitted:
                # Check for existing list using the string key
                current_list_exists = db.get_shopping_list(week_number_str)

                # Process and clean all inputs
                items_to_add_by_cat = {}
                for key in key_dict:
                    input_items = st.session_state.get(key, '')
                    if input_items:
                        # Clean input: split, strip whitespace and filter out empty strings
                        cleaned_items = [i.strip() for i in input_items.split(',') if i.strip()]
                        if cleaned_items:
                            items_to_add_by_cat[key] = cleaned_items

                if current_list_exists:
                    # Update existing list
                    if items_to_add_by_cat:
                        db.update_shopping_list(week_number_str, items_to_add_by_cat)
                        st.success("Items added to existing shopping list!")
                else:    
                    # Create new list
                    period = f"Shopping list for week from Thursday {week.thursday()} to Wednesday {next_week.wednesday()}"  
                    temp_shopping_list = shopping_list.copy()
                    
                    for key, items_list in items_to_add_by_cat.items():
                        temp_shopping_list[key]['items'].extend(items_list)
                        
                    db.enter_shopping_list_items(week_number_str, period, temp_shopping_list)
                    st.success("New shopping list created!")
                # Rerun to clear form and update the display
                safe_rerun()


    with col2:
        current_shopping_list = db.get_shopping_list(week_number_str)

        if current_shopping_list:
            st.caption("Click an item to remove it from this weeks list")

            for k, value in current_shopping_list["shopping_list"].items():
                for item in value["items"]:
                    st.button(
                        label=item,
                        key=f"{item}{str(uuid.uuid4())[:8]}",
                        on_click=db.remove_item_shopping_list,
                        args=(week_number_str, k, item),
                    )

            # Offer a single button to copy last week's list (outside the per-item loop)
            if st.button("Copy last week's list", key="copy_last_week"):
                    if db.copy_shopping_list(prev_week_str, week_number_str):
                        st.success("Copied last week's shopping list to this week!")
                        safe_rerun()

        else:
            st.subheader(
                f"You have not created a shopping list yet for week from Thursday {week.thursday()} to Wednesday {next_week.wednesday()}"
            )


#---RECIPES TAB---#            
if nav_menu == "Weekly recipes":
    col1, col2, col3 = st.columns([4,4,2], gap = "medium")
   
   
    with col1:
        st.subheader("This week's recipes:")  
       
        if len(db.get_recipe_status()) < 1:
            st.caption("This page will hold a clickable collection of recipes. \
                When you select one the idea is to both have it appear in a list on the first page and automatically add the ingredients to the shopping list.")
        else:
            st.caption("Click on a recipe to see the instructions or add the ingredients to the shopping list")
            for recipe in db.get_recipe_status():
                with st.expander(recipe["key"]):
                    "---"
                    for ingredient in recipe.get("ingredients", []):
                        st.write(ingredient)
                    '---'
                    for instruction in recipe.get("instructions", []):
                        st.write(instruction)
                    '---'
                    st.button(
                        label="Remove recipe from current week",
                        key=f'{recipe["key"]}t',
                        on_click=db.update_recipe_status,
                        args=(recipe["key"],),
                    )
                    # NEW FEATURE: Category Selection for Ingredients
                    category_keys = list(shopping_list.keys())
                    selected_category = st.selectbox(
                        "Add ingredients to this category:",
                        options=category_keys,
                        format_func=lambda x: shopping_list[x]['title'],
                        key=f'{recipe["key"]}_category',
                    )

                    st.button(
                        label="Add ingredients to shopping list",
                        key=f'{recipe["key"]}a',
                        on_click=db.add_ingredients_to_shopping_list,
                        args=(recipe["key"], week_number_str, selected_category),
                        type="primary",
                    )
       
       
    with col2:
        st.subheader("Enter new recipe")
        with st.form("recipe_entry_form", clear_on_submit=True):
                       
            st.text_input("Recipe Name:", key="name")
            "---"
            st.caption("Please enter ingredient amounts, separated by commas")
            st.text_area("Ingredients: ", key = "ingredients")
            "---"
            st.caption("Please enter instructions, separated by commas")            
            st.text_area("Instructions: ", key = "instructions")
           
            submitted = st.form_submit_button("Save recipe", type = "primary")
           
            if submitted:
               
               
                recipe_name = st.session_state["name"].title()
                #---
                recipe_ingredients = [f"- {i.strip()}" for i in st.session_state["ingredients"].split(",") if i.strip()]
                #---
                recipe_instructions = [i.strip() for i in st.session_state["instructions"].split(",") if i.strip()]
                for counter, instruction in enumerate(recipe_instructions, 1):
                    print(f"{counter}. {instruction.strip().capitalize()}")
                    recipe_instructions[counter-1] = f"{counter}. {instruction.strip().capitalize()}"
                #---
                db.enter_recipe(recipe_name, recipe_ingredients, recipe_instructions)
                st.success("Recipe saved!")
                safe_rerun()
               
           
           
    with col3:
        st.subheader("Recipe List: " )
        st.caption("Click a recipe to add it to this weeks list")
        for recipe in db.get_recipe_status("b"):
            st.button(label = recipe["key"],key = f'{recipe["key"]}f', on_click=db.update_recipe_status, args=(recipe["key"],))